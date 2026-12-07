#!/usr/bin/env python3
"""Assemble the dashboard and its mirrored assets for GitHub Pages."""

from __future__ import annotations

import argparse
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
INDEX_SOURCE = ROOT / "outputs/topic_discovery/index.html"
ASSET_ROOT = ROOT / "data/topics"


class LocalAssetParser(HTMLParser):
    """Collect static local URLs used by HTML elements."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paths: set[str] = set()

    def handle_starttag(self, _tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name not in {"href", "src"} or not value:
                continue
            if value.startswith(("http://", "https://", "data:", "javascript:", "#", "mailto:")):
                continue
            if "${" in value:
                continue
            path = urlsplit(value).path
            if path and not path.startswith("/"):
                self.paths.add(path)


def build_site(output_dir: Path) -> None:
    html = INDEX_SOURCE.read_text(encoding="utf-8")
    parser = LocalAssetParser()
    parser.feed(html)

    resolved: list[tuple[str, Path]] = []
    missing: list[str] = []
    for relative in sorted(parser.paths):
        source = (ASSET_ROOT / relative).resolve()
        try:
            source.relative_to(ASSET_ROOT.resolve())
        except ValueError:
            missing.append(relative)
            continue
        if not source.is_file():
            missing.append(relative)
        else:
            resolved.append((relative, source))

    if missing:
        raise FileNotFoundError("Dashboard assets missing from data/topics: " + ", ".join(missing))

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    for relative, source in resolved:
        destination = output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    shutil.copy2(INDEX_SOURCE, output_dir / "index.html")
    (output_dir / ".nojekyll").touch()
    print(f"Built {output_dir} with index.html and {len(resolved)} linked assets.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    build_site(args.output_dir.resolve())


if __name__ == "__main__":
    main()
