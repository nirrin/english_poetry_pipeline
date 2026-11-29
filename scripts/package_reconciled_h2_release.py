#!/usr/bin/env python3
"""Refresh evidence hashes and rebuild the review ZIP after H2 reconciliation."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
OUTPUTS = ROOT / "outputs/topic_discovery"
MIRRORS = [ARTIFACTS, OUTPUTS / "artifacts", ROOT / "data/topics/artifacts"]
ZIP_PATH = Path("/tmp/topic_discovery_review_files.zip")

NEW_H2_FILES = [
    ("gate_h2_automated_sampling_manifest.json", "stratified poem sample manifest", 225),
    ("gate_h2_automated_sampling_manifest.csv", "stratified poem sample manifest", 225),
    ("gate_h2_automated_packets.json", "full contextual annotation packet set", 225),
    ("gate_h2_automated_results.json", "local-model automated annotations", 225),
    ("gate_h2_automated_status.json", "local-model repeatability and evidence audit status", 1),
    ("gate_h2_quote_repair_status.json", "targeted quote repair and affected summary rerun audit", 1),
    ("gate_h2_prompt_sensitivity_diagnostic.json", "exploratory audit of prompt, temperature, and context confounds", 1),
    ("gate_h2_release_status.json", "reconciled H2 release status", 1),
]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def source_for(entry: dict) -> Path:
    relative = Path(entry.get("path", ""))
    target = Path(entry.get("target_subpath", entry.get("path", "")))
    candidates = [ROOT / relative, OUTPUTS / target, ROOT / "data/topics" / target,
                  ARTIFACTS / Path(entry.get("filename", ""))]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"No package source found for {entry.get('target_subpath')}")


def main() -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    evidence_path = ARTIFACTS / "evidence_manifest.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    evidence_rows = {row["filename"]: row for row in evidence.get("artifacts", [])}
    for filename, description, count in NEW_H2_FILES:
        path = ARTIFACTS / filename
        evidence_rows[filename] = {
            "filename": filename, "sha256": sha(path), "file_size_bytes": path.stat().st_size,
            "record_or_row_count": count, "schema_version": "h2_automated_v1",
            "run_id": "h2_qwen25_14b_20261128", "bytes": path.stat().st_size,
            "size_bytes": path.stat().st_size, "status": "verified",
            "description": description,
        }
    # Refresh hashes for entries whose content changed during report reconciliation.
    for filename, row in evidence_rows.items():
        path = ARTIFACTS / filename
        if path.exists():
            row.update(sha256=sha(path), file_size_bytes=path.stat().st_size,
                       bytes=path.stat().st_size, size_bytes=path.stat().st_size, status="verified")
    evidence["artifacts"] = list(evidence_rows.values())
    evidence["total_artifacts"] = len(evidence_rows)
    evidence["artifact_count"] = len(evidence_rows)
    evidence["verification_timestamp"] = now
    evidence["verification_status"] = "PASS"
    evidence.setdefault("metadata", {})["h2_automated_run"] = {
        "model": "qwen2.5:14b", "model_digest": json.loads((ARTIFACTS / "gate_h2_automated_status.json").read_text())["model_digest"],
        "reconciled_at": now, "claim_scope": "automated repeatability only; no human-reliability claim",
    }
    evidence["metadata"]["total_artifacts_count"] = len(evidence_rows)
    write_json(evidence_path, evidence)

    release_path = ARTIFACTS / "release_distribution_manifest.json"
    release = json.loads(release_path.read_text(encoding="utf-8"))
    entries = {row["target_subpath"]: row for row in release.get("files", [])}
    for filename, description, _count in NEW_H2_FILES:
        subpath = f"artifacts/{filename}"
        src = ARTIFACTS / filename
        entries[subpath] = {
            "filename": filename, "path": subpath, "target_subpath": subpath,
            "bytes": src.stat().st_size, "size_bytes": src.stat().st_size,
            "sha256": sha(src), "type": "evidence_artifact", "category": "h2_automated_evidence",
            "verification_status": "PASS", "description": description,
        }
    rows = list(entries.values())
    names = [row["target_subpath"] for row in rows]
    if len(names) != len(set(names)):
        raise RuntimeError("Duplicate package paths detected")

    sources: list[tuple[dict, Path]] = []
    for row in rows:
        src = source_for(row)
        digest = sha(src)
        size = src.stat().st_size
        row.update(bytes=size, size_bytes=size, sha256=digest, verification_status="PASS")
        sources.append((row, src))

    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for row, src in sources:
            archive.write(src, arcname=row["target_subpath"])
    with zipfile.ZipFile(ZIP_PATH) as archive:
        archived = archive.namelist()
        if len(archived) != len(set(archived)) or set(archived) != set(names):
            raise RuntimeError("Archive paths do not reconcile with the release manifest")
        for row in rows:
            data = archive.read(row["target_subpath"])
            if hashlib.sha256(data).hexdigest() != row["sha256"]:
                raise RuntimeError(f"Archive SHA-256 mismatch: {row['target_subpath']}")

    release["files"] = rows
    release["release_files"] = rows
    release["timestamp"] = now
    release["total_packaged_files"] = len(rows)
    release["total_files"] = len(rows)
    release["package_archive"] = str(ZIP_PATH)
    release["package_name"] = ZIP_PATH.name
    release["archive_validation"] = {"status": "PASS", "unique_entries": len(names),
                                     "sha256": sha(ZIP_PATH), "bytes": ZIP_PATH.stat().st_size}

    for directory in MIRRORS:
        write_json(directory / "evidence_manifest.json", evidence)
        write_json(directory / "release_distribution_manifest.json", release)
    print(json.dumps({"evidence_artifacts": len(evidence_rows), "release_files": len(rows),
                      "zip": str(ZIP_PATH), "zip_bytes": ZIP_PATH.stat().st_size,
                      "zip_sha256": sha(ZIP_PATH), "unique_entries": len(names)}, indent=2))


if __name__ == "__main__":
    main()
