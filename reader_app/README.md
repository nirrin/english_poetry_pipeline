# Where Motifs Gather — Reader

Standalone, local single-reader application for the 48-poem panel. Its code, protocol assets, static UI, and private runtime data live under this folder; it does not import project modules. The app uses Python 3.10+, its standard library, SQLite, and static HTML/CSS/JavaScript. PyArrow is needed only for the one-time Parquet import. It makes no network calls and binds to loopback only.

## Practice first

```bash
cd reader_app
python3 app.py demo
python3 app.py serve
```

Open http://127.0.0.1:8765. The practice database contains three synthetic poems and is separate from research data. Stop with Ctrl+C. Do not use a public server, LAN address, tunnel, or reverse proxy.

## Initialize the research panel

Install PyArrow in the trusted workstation's Python environment, then import the local Parquet file after the reader, release, source verification, and protocol handoff have been completed:

```bash
python3 -m pip install pyarrow
python3 app.py import-parquet ../research/Where_Motifs_Gather_R0_Panel_48.parquet
python3 app.py serve --db data/research.sqlite
```

The importer refuses an existing database and checks for 48 unique canonical IDs, 16 cases per family, the exact topic mapping, valid body hashes, and ordered segment mapping. The browser receives an opaque case alias, focal topic, poem body, safe segment coordinates, and the current round's draft. Other Parquet columns remain in the local source file and are never sent to the browser. Optional exact metadata masks can be supplied with `--mask-spans path.csv`; see `metadata_masks_template.csv`.

Runtime databases and backups are private research data. `data/` is excluded from Git; keep the source panel and any crosswalk access restricted according to the project handoff. Each round is locked case by case. Round 2 opens only 14 full days after the final Round 1 lock. The same reader completes both rounds, with new aliases and a shuffled order. The app does not expose prior answers between rounds.

## Backup

Use SQLite's backup API, not a file copy of the live WAL database:

```bash
python3 app.py backup --db data/research.sqlite backups/research_round1.sqlite
```

Backups and exports must remain outside Git and protected as restricted research data. The local app is not a multi-user security boundary: anyone with local account or filesystem access can inspect its database.

## Application structure

- `app.py`: local server, importer, validation, SQLite workflow, lock/seal logic, export.
- `static/`: reader interface and glossary; no remote assets.
- `protocol/`: frozen codebook materials used by the reader.
- `data/`, `backups/`: created at runtime and ignored by Git.

The supplied synthetic backend tests are retained as development artifacts. They have not been run as part of this implementation turn. No research database was initialized and no poem judgments were created.
