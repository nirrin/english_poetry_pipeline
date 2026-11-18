"""Corpus Quality Gate and Extraction Integrity Auditor (v0.5.1).

Audits poetry records for editorial contamination, merged collections,
fragmented texts, title-page copyright imprints, textual collation apparatus,
chronological causality violations, and tokenizer truncation.
"""

from __future__ import annotations
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
import pandas as pd


KNOWN_DRAMA_SPEAKERS: Set[str] = {
    "cuchullain", "barach", "hamilton", "burr", "abinoah", "moses",
    "sir peter", "john curzon", "alice", "squire", "the witch",
    "rapunzel", "the prince", "an angel", "sir bors", "politian",
    "castiglione", "san benito", "beatrice", "panthea", "chorus",
    "iacomo", "baldur", "odin", "hermod", "hoder", "loki", "valkyrie",
    "raphael", "mephistopheles", "faust", "gabriel", "michael",
    "the lord", "the girl", "procto-phantasmist", "attendant",
    "cenci", "orsino", "lucretia", "camillo", "marzio", "olimpio", "savella"
}

KNOWN_EDITORIAL_TITLE_PATTERNS = [
    re.compile(r"^page\s+\d+[\.\s]", re.IGNORECASE),
    re.compile(r"^notes\s+to\s+", re.IGNORECASE),
    re.compile(r"^advertisement", re.IGNORECASE),
    re.compile(r"^contents\b", re.IGNORECASE),
    re.compile(r"^table\s+of\s+contents", re.IGNORECASE),
    re.compile(r"^illustrated\s+catalogue", re.IGNORECASE),
    re.compile(r"^tennyson'?s\s+poems\b", re.IGNORECASE),
    re.compile(r"^transcriber'?s?\s+notes?", re.IGNORECASE),
    re.compile(r"^an\s+essay\s+in\s+character", re.IGNORECASE),
    re.compile(r"^not\s+john\s+mccrae\?", re.IGNORECASE),
    re.compile(r"^introductory\s+note", re.IGNORECASE),
    re.compile(r"^scituate,\s+june,\s+1895", re.IGNORECASE),
    re.compile(r"^gerard\s+m\.\s+hopkins", re.IGNORECASE),
    re.compile(r"^percy\s+b\.\s+shelley", re.IGNORECASE),
    re.compile(r"^the\s+cenci\b", re.IGNORECASE),
    re.compile(r"^notes?\s+on\s+the\s+text", re.IGNORECASE),
    re.compile(r"^editor'?s?\s+notes?", re.IGNORECASE),
    re.compile(r"^cancelled\s+fragments", re.IGNORECASE),
    re.compile(r"^cancelled\s+passage", re.IGNORECASE),
    re.compile(r"^the\s+lord\s+and\s+the\s+host\s+of\s+heaven", re.IGNORECASE),
    re.compile(r"^scenes\s+from\s+", re.IGNORECASE),
    re.compile(r"^author’?s?\s+preface", re.IGNORECASE),
    re.compile(r"^the\s+revolt\s+of\s+islam\s+a\s+poem\s+in\s+twelve\s+cantos", re.IGNORECASE),
    re.compile(r"^note\s*(?:\(\d+\)|\d+)?$", re.IGNORECASE),
    re.compile(r"^[‘\'\"]?\s*(?:pisa|rome|florence|london|paris|cambridge|oxford|scituate|edinburgh)[,\s]+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d)", re.IGNORECASE),
    re.compile(r"^the\s+siege\s+of\s+valencia", re.IGNORECASE),
    re.compile(r"^the\s+vespers\s+of\s+palermo", re.IGNORECASE),
    re.compile(r"^de\s+chatillon", re.IGNORECASE),
    re.compile(r"^a\s+dramatic\s+poem", re.IGNORECASE),
    re.compile(r"^frederick\s+a\.\s+stokes", re.IGNORECASE),
    re.compile(r"^printed\s+at\s+the\s+complete\s+press", re.IGNORECASE),
    re.compile(r"^the\s+complete\s+press", re.IGNORECASE),
    re.compile(r"^prose\b", re.IGNORECASE),
    re.compile(r"^poetry\b", re.IGNORECASE),
    re.compile(r"^some\s+books\s+by", re.IGNORECASE),
    re.compile(r"^part\s+(?:one|two|three|four|five|[ivxlcdm]+|\d+)$", re.IGNORECASE),
    re.compile(r"^part\s+(?:first|second|third|fourth|fifth|sixth)$", re.IGNORECASE),
    re.compile(r"^first\s+part\b", re.IGNORECASE),
    re.compile(r"^second\s+part\b", re.IGNORECASE),
    re.compile(r"^third\s+part\b", re.IGNORECASE),
    re.compile(r"^(?:first|second|third|fourth)\s+series$", re.IGNORECASE),
    re.compile(r"^critical\s+extracts\b", re.IGNORECASE),
    re.compile(r"^tales\s+and\s+historic\s+scenes", re.IGNORECASE),
    re.compile(r"^charlotte\s+porter", re.IGNORECASE),
    re.compile(r"^helen\s+a\.?\s+clarke", re.IGNORECASE),
    re.compile(r"^the\s+musician'?s?\s+tale\s+the\s+saga\s+of\s+king\s+olaf", re.IGNORECASE),
    re.compile(r"^a\s+golden\s+legend$", re.IGNORECASE),
    re.compile(r"^\(“?[A-Z\s'’—\.-]+\.?\s*”?\)$"),
    re.compile(r"^cabinet\s+editions\s+of\s+the\s+poets", re.IGNORECASE),
    re.compile(r"\b(?:iona\s+taurina|a\s+boar|second\s+boar|pupil|wise\s+man|purganax|swellfoot|cyprian)\b", re.IGNORECASE),
    re.compile(r"^(?:enter\s+|exit\b|exeunt\b|act\s+[ivxlcdm\d]+|scene\s+[ivxlcdm\d]+)", re.IGNORECASE),
    re.compile(r"\b(?:dramatis\s+person|the\s+persons\s+of\s+the\s+play|the\s+hour-glass)\b", re.IGNORECASE),
    re.compile(r"^printed\s+(?:in\s+england|at\s+the|by\b)", re.IGNORECASE),
    re.compile(r"^produced\s+by\b", re.IGNORECASE),
    re.compile(r"distributed\s+proofreading", re.IGNORECASE),
    re.compile(r"pgdp\.net", re.IGNORECASE),
    re.compile(r"^project\s+gutenberg", re.IGNORECASE),
]

MONOLITHIC_EPICS: Set[str] = {
    "don juan", "aurora leigh", "the song of hiawatha", "in memoriam",
    "in memoriam a.h.h.", "the prelude", "childe harold's pilgrimage",
    "the ring and the book", "marmion", "the lady of the lake",
    "evangeline", "paradise lost", "the faerie queene", "hyperion",
    "miss kilmansegg and her precious leg", "miss kilmansegg and her precious leg a golden legend",
    "the saga of king olaf", "the musicians tale the saga of king olaf"
}


def is_verse_line(s: str) -> bool:
    """Determine whether a line resembles poetic verse rather than prose or headings."""
    if not s or s.isupper():
        return False
    if re.search(r'(\.{2,}|\s{2,}\d+$)', s):
        return False
    clean = re.sub(r'°?\d+$', '', s).strip(' \t=')
    if not (4 <= len(clean) <= 95):
        return False
    first_char = s.lstrip(' \t\"“\'‘`—([{:;«|')[:1]
    if not first_char:
        return False
    return first_char.isalpha() or first_char in '\"“\'‘`—([{«'


def clean_poem_text(text: str) -> str:
    """Clean poem text by stripping editorial imprints, collation apparatus, bracketed headnotes, and trailing notes."""
    if not text:
        return text

    # 1. Strip leading title-page publisher imprint blocks (e.g. Tennyson In Memoriam Moxon imprint)
    lines = text.split("\n")
    start_idx = 0
    while start_idx < min(25, len(lines)):
        l = lines[start_idx].strip()
        if re.search(r"\b(?:LONDON:\s*EDWARD MOXON|BRADBURY AND EVANS|CHISWICK PRESS|ALL RIGHTS RESERVED|SET UP, ELECTROTYPED)\b", l, re.I):
            start_idx += 1
            while start_idx < min(30, len(lines)) and not lines[start_idx].strip():
                start_idx += 1
            continue
        break
    if start_idx > 0 and start_idx < len(lines):
        text = "\n".join(lines[start_idx:]).strip()

    # 2. Strip bracketed publication/editorial headnotes (e.g. [Composed in Switzerland, July, 1816...], [Published by Mrs. Shelley...], [Printed at the end...])
    # Matches at start of text or following title lines before verse begins
    text = re.sub(
        r"(?:\n|^)\s*\[(?:Composed|Published|Printed|Written|First published|Draft|See Editor|Of the following|From)[^\]]{10,1200}\]\s*(?=\n|$)",
        "\n",
        text,
        flags=re.IGNORECASE
    ).strip()

    # 3. Strip trailing Transcriber's Notes / Gutenberg table boxes
    pat_transcriber = re.compile(
        r"\n\s*(?:TRANSCRIBER(?:’S|'S)?\s+NOTES?:|Transcriber's note:|Transcriber’s note:|\[Transcriber's note:|\+[-]{10,}\+).*$",
        re.DOTALL | re.IGNORECASE
    )
    text = pat_transcriber.sub("", text).strip()

    # 4. Strip trailing printer colophons
    pat_colophon = re.compile(
        r"\n\s*(?:CHISWICK PRESS:?|PRINTED BY|COLOPHON:?).*$",
        re.DOTALL | re.IGNORECASE
    )
    text = pat_colophon.sub("", text).strip()

    # 5. Strip trailing textual collation apparatus / variant notes (e.g. Shelley Mont Blanc NOTES:, Browning A Light Woman NOTES:, Scott ABBREVIATIONS USED IN THE NOTES)
    pat_notes = re.compile(
        r"\n\s*(?:(?:TEXTUAL\s+|CRITICAL\s+)?NOTES?|FOOTNOTES?|ABBREVIATIONS\s+USED\s+IN\s+THE\s+NOTES)\s*:(?:\s*\n|$).*$",
        re.DOTALL | re.IGNORECASE
    )
    text = pat_notes.sub("", text).strip()

    # 6. Strip trailing transcriber and editorial comments
    pat_transcriber_comments = re.compile(
        r"\n\s*\[(?:I cannot agree|Transcriber of the PG text|Transcriber|Editor|Publisher|Footnote\s+\d+).*?\]\s*$",
        re.DOTALL | re.IGNORECASE
    )
    text = pat_transcriber_comments.sub("", text).strip()

    # 7. Strip trailing independent fragment boundary if unsegmented (e.g. Shelley Time Long Past -> Fragment)
    pat_fragment = re.compile(
        r"\n\s*(?:\*\s+\*\s+\*\s*\n+)?\s*(?:FRAGMENT|CANCELLED PASSAGE):\s+[A-Z\s'’“”—]+.*$",
        re.DOTALL
    )
    text = pat_fragment.sub("", text).strip()

    return text


@dataclass
class QualityCheckResult:
    """Audit result for a single poetry observation."""

    canonical_poem_id: str
    status: str  # "pass", "quarantine", "review_required_by_rules"
    flags: List[str] = field(default_factory=list)
    word_count: int = 0
    line_count: int = 0
    token_count_est: int = 0
    prose_density_score: float = 0.0
    text_hash: str = ""
    first_publication_year: Optional[int] = None
    source_edition_year: Optional[int] = None
    cleaned_text: str = ""


class CorpusQualityGate:
    """Automated extraction and metadata quality audit engine."""

    def __init__(self, monolithic_titles: Optional[Set[str]] = None, *, require_provenance: bool = False, bodies_dir=None):
        self.monolithic_titles = monolithic_titles or MONOLITHIC_EPICS
        self.require_provenance = require_provenance
        self.bodies_dir = Path(bodies_dir) if bodies_dir else Path(__file__).resolve().parents[1] / "data/prepared/bodies"
        self.seen_hashes: Dict[str, str] = {}  # hash -> canonical_id

    def audit_record(self, row: Dict[str, Any] | pd.Series) -> QualityCheckResult:
        """Audit a single poetry record against all extraction integrity criteria."""
        cid = str(row.get("canonical_poem_id", row.get("occurrence_id", "unknown")))
        title = str(row.get("poem_title", "")).strip()
        raw_text = str(row.get("poem_text", ""))
        if row.get('text_transform') in ('source_profile_v3', 'source_profile_v3_identity'):
            from src.corpus.source_profiles import model_view
            text = model_view(raw_text, row.get('text_transform'))
        else:
            raw_text = raw_text.strip()
            text = clean_poem_text(raw_text)
        author = str(row.get("poet", row.get("author", ""))).strip()
        gid = str(row.get("gutenberg_id", "")).strip()

        flags = []
        status = "pass"
        if str(row.get('authorship_review_required', '')).strip().lower() not in ('','false','0','no','n'):
            flags.append('unresolved_poem_authorship')
            status = 'review_required_by_rules'

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        line_count = len(lines)
        words = text.split()
        word_count = len(words)
        token_count_est = int(word_count * 1.3)  # WordPiece estimate for English poetry

        if self.require_provenance:
            from src.corpus.integrity import audit_observation
            integrity = audit_observation(dict(row), self.bodies_dir)
            if integrity['status'] != 'PASS':
                flags.append('source_integrity:' + integrity.get('reason', integrity['status']))
                status = 'quarantine' if integrity['status'] in ('FAIL', 'ERROR') else 'review_required_by_rules'
        region = str(row.get('region_type', 'unknown'))
        if region not in ('unknown', 'poem_body', '', 'nan'):
            flags.append('non_poem_source_region:' + region)
            status = 'quarantine'

        # 1. Normalized text hash for duplicate detection
        norm_text = re.sub(r"[^\w\s]", "", text.lower())
        norm_text = re.sub(r"\s+", " ", norm_text).strip()
        text_hash = hashlib.sha256(norm_text.encode("utf-8")).hexdigest()[:16]

        if norm_text and text_hash in self.seen_hashes:
            dup_id = self.seen_hashes[text_hash]
            flags.append(f"duplicate_canonical_work(duplicate_of:{dup_id})")
            status = "quarantine"
        elif norm_text:
            self.seen_hashes[text_hash] = cid

        # 2. Drama speaker cues & dialogue detection
        clean_title_lower = re.sub(r"[^\w\s]", "", title.lower()).strip()
        title_norm = clean_title_lower
        is_monolithic = any(m in title_norm for m in self.monolithic_titles)

        if not is_monolithic:
            if clean_title_lower in KNOWN_DRAMA_SPEAKERS or any(clean_title_lower.startswith(f"{sp} ") for sp in KNOWN_DRAMA_SPEAKERS):
                flags.append(f"verse_drama_dialogue_fragment({title})")
                status = "quarantine"

            # Check for structural dramatic dialogue: multiple character speech turns and stage directions
            speaker_turns = len(re.findall(r"^[A-Z][A-Z\s\.\-]{1,25}:", text, flags=re.MULTILINE))
            stage_dirs = len(re.findall(r"\[(?:Enter|Exit|Exeunt|Aside|Re-enter|To\s+[A-Z]+|A loud|He dies)[^\]]*\]", text, re.IGNORECASE)) + len(re.findall(r"_(?:Enter|Exit|Exeunt|Pupils|The pupils)[^_]*_", text, re.IGNORECASE))
            if speaker_turns >= 2 or stage_dirs >= 2 or (speaker_turns >= 1 and stage_dirs >= 1) or (re.search(r"\b(?:SCENE\s+[IVXLCDM\d]+|ACT\s+[IVXLCDM\d]+)\b", text, re.IGNORECASE) and word_count < 3000):
                flags.append(f"structural_dramatic_dialogue({title})")
                status = "quarantine"

        # 3. Editorial contamination in title
        for pat in KNOWN_EDITORIAL_TITLE_PATTERNS:
            if pat.search(title):
                flags.append(f"editorial_contamination_title({title})")
                status = "quarantine"
                break

        # Check for Gutenberg production credit or transcriber boilerplate
        if re.search(r"\b(?:produced\s+by\b.*\bdistributed\s+proofreading|pgdp\.net|online\s+distributed\s+proofreading|internet\s+archive)\b", text, re.I) or \
           re.search(r"\b(?:produced\s+by\b|distributed\s+proofreading|pgdp\.net)\b", title, re.I):
            flags.append(f"gutenberg_production_credit({title})")
            status = "quarantine"

        # Check for prose reviews or critical essays masquerading as poetry
        if re.search(r"\b(?:Quarterly\s+Review|North\s+American\s+Review|Edinburgh\s+Monthly\s+Review|Blackwood'?s\s+Magazine|Critical\s+Extracts\s+from\s+Reviews)\b", text, re.IGNORECASE):
            flags.append(f"prose_literary_review({title})")
            status = "quarantine"

        # Check for table-of-contents or index block masquerading as poem
        toc_lines = len(re.findall(r"(?:[A-Z\s]{4,}\s+\.{2,}|\b[A-Z\s]{4,}\s+\d+\b)", text))
        if toc_lines >= 4:
            flags.append(f"table_of_contents_block({title})")
            status = "quarantine"

        # 4. Book title page & copyright imprint detection
        if re.search(r"\b(?:all\s+rights\s+reserved|the\s+macmillan\s+company|set\s+up,\s+electrotyped|copyright,\s*19\d\d|london:\s*edward\s+moxon)\b", text, re.IGNORECASE) and word_count < 200:
            flags.append(f"title_page_copyright_imprint({title})")
            status = "quarantine"

        # 5. Textual collation apparatus detection (Shelley notes, etc.)
        if re.search(r"\b(?:editio\s+princeps|departed\s+from\s+the\s+text\s+of|transcript\s+by\s+mrs\.\s+shelley|bodleian\s+manuscript|following\s+list\s+indicates\s+the\s+places)\b", text, re.IGNORECASE) and word_count < 600:
            flags.append(f"textual_collation_apparatus({title})")
            status = "quarantine"

        if re.search(r"\n\s*(?:NOTES|TEXTUAL NOTES):\s*\n\s*_\d+\s+", text):
            flags.append(f"textual_collation_apparatus({title})")
            status = "quarantine"

        # Check for unseparated internal poem boundaries
        if re.search(r"\n\s*(?:\*\s+\*\s+\*\s*\n+)?\s*(?:FRAGMENT|CANCELLED PASSAGE):\s+[A-Z\s'’“”—]+", text):
            flags.append(f"internal_poem_boundary({title})")
            status = "quarantine"

        # 6. Check first 5 lines for editorial boilerplate
        for l in lines[:5]:
            for pat in KNOWN_EDITORIAL_TITLE_PATTERNS:
                if pat.search(l):
                    flags.append(f"editorial_boilerplate_in_text({l[:40]})")
                    status = "quarantine"
                    break

        # 7. Prose density features (editorial essays masquerading as poetry)
        avg_line_len = (sum(len(l) for l in lines) / max(1, line_count))
        words_per_line = word_count / max(1, line_count)
        prose_density = float(min(1.0, max(0.0, (avg_line_len - 55.0) / 35.0)))
        if words_per_line > 18.0 and avg_line_len > 80.0 and word_count > 100:
            flags.append(f"high_prose_density(avg_line_len={avg_line_len:.1f},words_per_line={words_per_line:.1f})")
            status = "quarantine"

        # Check for dramatis personae or drama apparatus
        if "dramatis person" in clean_title_lower or "dramatis person" in text.lower():
            flags.append("verse_drama_dialogue_fragment(dramatis_personae)")
            status = "quarantine"

        # Check for prose editorial/publication notes (e.g. Poe Note 1845, Shelley Pisa notes)
        if word_count < 150 and re.search(r"\b(?:plagiarism|republish|crude compositions|original edition|manuscript|collated|transcriber|biographical list)\b", text, re.I):
            flags.append("editorial_prose_note")
            status = "quarantine"

        # 8. Merged collection / unsegmented verse drama check
        title_norm = clean_title_lower
        is_monolithic = any(m in title_norm for m in self.monolithic_titles)
        if word_count > 3500 and not is_monolithic:
            flags.append(f"potential_merged_or_dramatic_work(word_count={word_count})")
            if status != "quarantine":
                status = "review_required_by_rules"

        # Check for unsegmented collection containing multiple internal italicized poem titles
        underscored_titles = len(re.findall(r"\n\s*_[A-Z][A-Za-z\s,\'’—\.\?!]+_\s*\n", text))
        if underscored_titles >= 3 and not is_monolithic:
            flags.append(f"unsegmented_collection_multiple_poems({underscored_titles}_titles)")
            status = "quarantine"

        # Check for publisher/printer text in poem body
        if re.search(r"\b(?:frederick\s+a\.\s+stokes|printed\s+at\s+the\s+complete\s+press|the\s+complete\s+press|printed\s+in\s+england\s+at|by\s+chatto\s+&\s+windus)\b", text, re.IGNORECASE):
            flags.append("publisher_or_printer_text_in_body")
            status = "quarantine"

        # 9. Incomplete or fragmented poetry check (headings, epigraphs, or sub-stanzas)
        verse_line_count = sum(1 for l in lines if is_verse_line(l))
        if (line_count < 3 and word_count < 15) or (line_count <= 4 and word_count < 15 and verse_line_count <= 1):
            flags.append(f"incomplete_heading_or_epigraph_fragment(lines={line_count},verse_lines={verse_line_count},words={word_count})")
            status = "quarantine"

        # 10. Chronological causality check
        pub_year = None
        src_year = None
        try:
            raw_pub = row.get("first_publication_year") or row.get("year")
            if pd.notna(raw_pub) and str(raw_pub).strip() not in ("", "nan", "N/A"):
                pub_year = int(float(raw_pub))
        except Exception:
            pass

        try:
            raw_src = row.get("source_edition_year")
            if pd.notna(raw_src) and str(raw_src).strip() not in ("", "nan", "N/A"):
                src_year = int(float(raw_src))
        except Exception:
            pass

        if pub_year is not None and src_year is not None:
            if pub_year > src_year:
                flags.append(f"chronological_causality_violation(pub={pub_year}>edition={src_year})")
                status = "quarantine"

        # 11. Multi-chunk scoring diagnostic (poem exceeds 192 tokens; handled by chunk-mean pooling and stanza scoring with zero truncation)
        if token_count_est > 192:
            flags.append(f"multi_chunk_scoring_applied(tokens_est={token_count_est})")

        return QualityCheckResult(
            canonical_poem_id=cid,
            status=status,
            flags=flags,
            word_count=word_count,
            line_count=line_count,
            token_count_est=token_count_est,
            prose_density_score=round(prose_density, 3),
            text_hash=text_hash,
            first_publication_year=pub_year,
            source_edition_year=src_year,
            cleaned_text=text,
        )

    def audit_dataframe(
        self,
        df: pd.DataFrame,
        out_path: Optional[Path | str] = None,
        quarantine_path: Optional[Path | str] = None,
        review_path: Optional[Path | str] = None,
    ) -> pd.DataFrame:
        """Audit an entire dataframe of poems and export audit, quarantine, and review queues."""
        self.seen_hashes.clear()
        results = [self.audit_record(row) for _, row in df.iterrows()]

        audit_df = pd.DataFrame([
            {
                "canonical_poem_id": r.canonical_poem_id,
                "status": r.status,
                "flags": "; ".join(r.flags) if r.flags else "none",
                "word_count": r.word_count,
                "line_count": r.line_count,
                "token_count_est": r.token_count_est,
                "prose_density_score": r.prose_density_score,
                "first_publication_year": r.first_publication_year,
                "source_edition_year": r.source_edition_year,
                "text_hash": r.text_hash,
            }
            for r in results
        ])

        if out_path:
            p = Path(out_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            audit_df.to_csv(p, index=False)

        if quarantine_path:
            q_p = Path(quarantine_path)
            q_p.parent.mkdir(parents=True, exist_ok=True)
            q_mask = audit_df["status"] == "quarantine"
            df[q_mask].to_csv(q_p, index=False)

        if review_path:
            r_p = Path(review_path)
            r_p.parent.mkdir(parents=True, exist_ok=True)
            r_mask = audit_df["status"] == "review_required_by_rules"
            df[r_mask].to_csv(r_p, index=False)

        return audit_df
