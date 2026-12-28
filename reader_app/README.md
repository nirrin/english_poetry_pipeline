# Where Motifs Gather — Reader

Standalone, local single-reader application for the 16-poem **Birds & Birdsong** panel. Its code, protocol assets, static UI, and private runtime data live under this folder; it does not import project modules. The app uses Python 3.10+, its standard library, SQLite, and static HTML/CSS/JavaScript. PyArrow is needed only for the one-time Parquet import. It makes no network calls and binds to loopback only.

## Practice first

```bash
cd reader_app
python3 app.py demo
python3 app.py serve
```

Open http://127.0.0.1:8765. The practice database contains three synthetic Birds & Birdsong poems and is separate from research data. Stop with Ctrl+C. Do not use a public server, LAN address, tunnel, or reverse proxy.

## Initialize the research panel

Install PyArrow in the trusted workstation's Python environment, then import the local Parquet file only after the reader, release, source verification, independent R0 private crosswalk/membership verification, and protocol handoff have been completed. The confirmation flag is required and does not perform that verification:

```bash
python3 -m pip install pyarrow
python3 app.py import-parquet ../research/Where_Motifs_Gather_R0_Panel_48.parquet --confirm-private-key
python3 app.py serve --db data/research.sqlite
```

The importer refuses an existing database, filters to the `birds` family (`Birds and birdsong`), and checks for 16 unique canonical IDs (one per period × retrieval-stratum cell), the exact topic mapping, valid body hashes, and ordered segment mapping. The browser receives an opaque case alias, focal topic, poem body, safe segment coordinates, and the current round's draft. Other Parquet columns remain in the local source file and are never sent to the browser. Optional exact metadata masks can be supplied with `--mask-spans path.csv`; see `metadata_masks_template.csv`.

Runtime databases and backups are private research data. `data/` is excluded from Git; keep the source panel and any crosswalk access restricted according to the project handoff. Each round is locked case by case. Round 2 opens only 14 full days after the final Round 1 lock. The same reader completes both rounds, with new aliases and a shuffled order. The app does not expose prior answers between rounds.

## Backup

Use SQLite's backup API, not a file copy of the live WAL database:

```bash
python3 app.py backup --db data/research.sqlite backups/research_round1.sqlite
```

Backups and exports must remain outside Git and protected as restricted research data. The local app is not a multi-user security boundary: anyone with local account or filesystem access can inspect its database.

## Reader Workbench v1.1

The v1.1 form uses structured coverage, recognition, motif-presence uncertainty, function alternative, and function uncertainty choices. Theme and function labels remain reader-authored. Direct/Contextual theme links require a concise explanation; Incidental links require evidence with an optional explanation. `assessment_spec.json` identifies the frozen choices and applicability rules. The app hashes a sorted, compact JSON mapping of each listed release artifact to its SHA-256; the database stores the artifact hashes, aggregate hash and form version. Serving or saving research work stops if they do not match. Historical codebooks remain unchanged.

The pane width and reading position are presentation state scoped by round alias and display-text hash. They do not include judgments. Browser spellcheck uses local browser support. No remote assets or proofing services are used.

## Application structure

- `app.py`: local server, importer, validation, SQLite workflow, lock/seal logic, export.
- `static/`: reader interface and glossary; no remote assets.
- `protocol/`: frozen codebook materials used by the reader.
- `data/`, `backups/`: created at runtime and ignored by Git.

Backend tests use only the synthetic demo poems. At v1.1 implementation, five backend tests pass; the HTTP/resume test cannot bind a socket in this restricted execution environment. No research database is present in this checkout and no poem judgments were created. Complete the practice workflow and workload measurement described in the protocol before research initialization.
