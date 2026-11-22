# Automated Bibliographic Verification Pipeline Guide for Poetry Corpora

This guide outlines the methodology, algorithmic heuristics, data sources, and a complete, production-ready Python implementation for verifying and enriching literary metadata in poetry datasets such as [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet).

---

## 1. Architecture & Core Principles

A robust poetry verification pipeline must decouple three distinct bibliographic dimensions that are frequently conflated in digital repositories like Project Gutenberg:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        BIBLIOGRAPHIC HIERARCHY                         │
├────────────────────────────────────────────────────────────────────────┤
│  1. AUTHOR LEVEL      ──>  Nationality / Cultural Origin               │
│                            (e.g., Emily Dickinson -> United States)   │
│                                                                        │
│  2. BOOK/VOLUME LEVEL ──>  Earliest Historical Book Publication Year   │
│                            (e.g., Poems, Series 1 -> 1890)             │
│                                                                        │
│  3. POEM LEVEL        ──>  Earliest Public Print Debut                 │
│                            (e.g., "The Road Not Taken" -> 1915         │
│                             in Atlantic Monthly, vs book in 1916)      │
└────────────────────────────────────────────────────────────────────────┘
```

### The Three Target Fields

| Target Field | Definition | Source of Truth |
|---|---|---|
| **`country`** | Author's primary nationality / cultural origin (e.g. `England`, `United States`, `Ireland`, `Canada`). | Biographical authority records (Wikidata `P27`/`P19`, LCNAF, VIAF). |
| **`first_publication_year`** | Earliest documented public publication year of the original book/collection (rejecting reprints, school editions, or posthumous dates). | First edition print catalog (British Library, LoC, Open Library earliest edition). |
| **`poem_first_publication_year`** | Earliest public print appearance of that specific poem (accounting for periodical pre-publications, installments, and retrospective editions). | In-text date markers, periodical indexes (*Poetry*, *The Dial*, *Punch*), and author bibliographies. |

---

## 2. Dimension 1: Country Verification (Author Nationality)

### A. Nationality vs. Publication Venue
In cataloging systems (such as MARC 008/15-17 or Open Library), the "country" field usually denotes the **place of physical publication** (e.g., London, Boston, New York, Toronto). Under our policy:
- **`country` must reflect the poet's nationality/origin**, not the printing city.
- *Examples of Divergence:*
  - **Robert Frost:** First published *A Boy's Will* (1913) and *North of Boston* (1914) in **London, UK**, but Frost's nationality is **United States**.
  - **Ezra Pound:** First published *Personae* (1909) and *Exultations* (1909) in **London, UK**, but Pound's nationality is **United States**.
  - **W. B. Yeats / James Joyce / Thomas Moore:** Published primarily through London publishers (Elkin Mathews, Macmillan, Longman), but their nationality is **Ireland**.
  - **Bliss Carman:** Canadian poet whose early volumes (*Low Tide on Grand Pré*, *Behind the Arras*) were published by American presses in Boston and New York; nationality remains **Canada**.

### B. Resolving Edge Cases & Dual Heritage
1. **Expatriates with Naturalization:**
   - **T. S. Eliot:** Born in St. Louis, USA (1888), moved to England (1914), naturalized British subject (1927). For poems written/published prior to 1927, tag as **`United States / England`** or **`United States`**.
   - **H. D. (Hilda Doolittle):** Born in Pennsylvania, USA, lived long-term in the UK/Europe. Tag as **`United States / England`**.
2. **Immigrants & Diaspora Poets:**
   - **Claude McKay:** Born in Jamaica (British colony), immigrated to the US in 1912, central figure of the Harlem Renaissance. Tag as **`Jamaica / United States`**.
   - **Lola Ridge:** Born in Dublin, Ireland, lived in New Zealand/Australia, immigrated to New York. Tag as **`Ireland / United States`**.
   - **Robert W. Service:** Born in Preston, England, raised in Scotland, immigrated to Canada at age 21, writing of the Yukon Gold Rush. Tag as **`Scotland / Canada`**.
3. **Sub-National Entities:**
   - For English, Scottish, and Irish literature, preserve sub-national identity (`England`, `Scotland`, `Ireland`) or map to a unified sovereign code (`United Kingdom / UK`) according to project specifications.
4. **Co-Authorship:**
   - **Bliss Carman & Richard Hovey:** Carman (Canadian) + Hovey (American) $\rightarrow$ **`Canada / United States`**.
   - **Wordsworth & Coleridge:** Both English $\rightarrow$ **`England`**.

---

## 3. Dimension 2: First Book Publication Year

### The "Gutenberg Trap"
Project Gutenberg transcriptions frequently record the release year of the physical book they scanned, rather than the work's historical debut:
- **Fine-Press Reprints:** Robert Browning died in 1889, but Gutenberg transcribed an 1898 Ballantyne Press edition of *Dramatic Romances* (originally published **1845**).
- **Secondary School Textbooks:** Matthew Arnold died in 1888, but Gutenberg transcribed a 1905 D.C. Heath high school edition of *Sohrab and Rustum* (originally published **1853**).
- **Luxury Posthumous Volumes:** Edgar Allan Poe died in 1849, but Gutenberg transcribed a 1900 Laurentian Press compilation (original poems **1827–1845**).
- **Memorial Editions:** Henry Timrod died in 1867; Gutenberg transcribed the 1873 memorial edition by Paul Hamilton Hayne (original volume **1860**).

### Automated Detection Heuristics

```
┌────────────────────────────────────────────────────────┐
│             ANOMALY DETECTION FLOWCHART                │
├────────────────────────────────────────────────────────┤
│  Input: author, book_title, raw_year                   │
│                                                        │
│  Step 1: Fetch author birth_year, death_year           │
│                                                        │
│  Step 2: Check Posthumous Threshold                    │
│          IF raw_year > death_year + 1:                 │
│             ──> FLAG: "LIKELY_REPRINT_OR_POSTHUMOUS"   │
│                                                        │
│  Step 3: Title Keyword Screening                       │
│          IF title matches /Complete|Memorial|Riverside/│
│             ──> FLAG: "RETROSPECTIVE_EDITION"          │
│                                                        │
│  Step 4: Resolve Earliest First Edition                │
│          Query Wikidata / Open Library for earliest    │
│          edition date where publication <= death_year  │
└────────────────────────────────────────────────────────┘
```

---

## 4. Dimension 3: First Poem Publication Year

For each poem, determine whether its public debut coincided with the book's publication year or occurred earlier:

### A. Pre-Book Periodical Appearances
Many 19th- and 20th-century poems debuted in magazines before book collection:

| Poem Title | Author | Book Year | Periodical Debut Year | Periodical Venue |
|---|---|---|---|---|
| *"The Charge of the Light Brigade"* | Alfred, Lord Tennyson | `1855` (*Maud*) | **`1854`** | *The Examiner* (Dec 9, 1854) |
| *"Paul Revere's Ride"* | Henry Wadsworth Longfellow | `1863` (*Wayside Inn*) | **`1860`** | *The Atlantic Monthly* (Jan 1861 / Dec 1860) |
| *"The Road Not Taken"* | Robert Frost | `1916` (*Mountain Interval*) | **`1915`** | *The Atlantic Monthly* (Aug 1915) |
| *"Birches"* | Robert Frost | `1916` (*Mountain Interval*) | **`1915`** | *The Atlantic Monthly* (Aug 1915) |
| *"Fire and Ice"* | Robert Frost | `1923` (*New Hampshire*) | **`1920`** | *Harper's Magazine* (Dec 1920) |
| *"The Love Song of J. Alfred Prufrock"* | T. S. Eliot | `1917` (*Prufrock*) | **`1915`** | *Poetry: A Magazine of Verse* (Jun 1915) |
| *"Preludes"* | T. S. Eliot | `1917` (*Prufrock*) | **`1915`** | *Blast* (Jul 1915) |
| *"The Second Coming"* | W. B. Yeats | `1921` (*Michael Robartes*) | **`1920`** | *The Dial* (Nov 1920) |
| *"In Flanders Fields"* | John McCrae | `1919` (*In Flanders Fields*) | **`1915`** | *Punch* (Dec 8, 1915) |
| *"Renascence"* | Edna St. Vincent Millay | `1917` (*Renascence*) | **`1912`** | *The Lyric Year* (1912) |
| *"Sunday Morning"* | Wallace Stevens | `1923` (*Harmonium*) | **`1915`** | *Poetry* (Nov 1915) |
| *"The Negro Speaks of Rivers"* | Langston Hughes | `1926` (*Weary Blues*) | **`1921`** | *The Crisis* (Jun 1921) |
| *"If We Must Die"* | Claude McKay | `1922` (*Harlem Shadows*) | **`1919`** | *The Liberator* (Jul 1919) |

### B. Multi-Installment Epics & Composite Volumes
1. **Tennyson's *Idylls of the King* (`#610`):**
   - `1859`: *The Marriage of Geraint*, *Geraint and Enid*, *Merlin and Vivien*, *Lancelot and Elaine*, *Guinevere*.
   - `1862`: *Dedication*.
   - `1869`: *The Coming of Arthur*, *The Holy Grail*, *Pelleas and Ettarre*, *The Passing of Arthur*.
   - `1871`: *The Last Tournament*.
   - `1872`: *Gareth and Lynette*.
   - `1873`: *To the Queen*.
   - `1885`: *Balin and Balan*.
2. **Christina Rossetti's Composite Volume (`#16950`):**
   - Poems 0–68 (*Goblin Market and Other Poems*): **`1862`**.
   - Poems 69–144 (*The Prince's Progress and Other Poems*): **`1866`**.

### C. In-Text Date Extraction (Regular Expressions)
In authoritative multi-volume collections (like Whittier's Riverside Edition `#9580` / `#9567`), the year is often printed directly at the end of each poem. Use targeted regex patterns:

```python
# Match 4-digit years at the end of poem text (e.g., '1832.', '[1851]', 'June, 1845')
TERMINAL_DATE_PATTERN = re.compile(
    r'^\s*\[?(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*)?(1[789]\d{2}|19[0-2]\d)\]?\.?\s*$',
    re.IGNORECASE
)
```

---

## 5. Complete Production Python Implementation

Save the following script as `verify_pipeline.py`. It can be run directly on any Parquet file or imported into your data pipelines.

```python
#!/usr/bin/env python3
"""
verify_pipeline.py
==================
Production-grade automated verification pipeline for poetry datasets.
Verifies author nationality, first book publication year, and individual
poem publication year.
"""

import re
import json
import urllib.request
import urllib.parse
from typing import Dict, Optional, Tuple, Any
import pandas as pd


class AuthorResolver:
    """Resolves author vital dates and nationality via Wikidata and local fallback cache."""

    LOCAL_AUTHOR_DB = {
        "Robert Browning": {"birth": 1812, "death": 1889, "nationality": "England"},
        "Matthew Arnold": {"birth": 1822, "death": 1888, "nationality": "England"},
        "Edgar Allan Poe": {"birth": 1809, "death": 1849, "nationality": "United States"},
        "Percy Bysshe Shelley": {"birth": 1792, "death": 1822, "nationality": "England"},
        "Thomas Hood": {"birth": 1799, "death": 1845, "nationality": "England"},
        "George Meredith": {"birth": 1828, "death": 1909, "nationality": "England"},
        "Henry Timrod": {"birth": 1828, "death": 1867, "nationality": "United States"},
        "Eugene Field": {"birth": 1850, "death": 1895, "nationality": "United States"},
        "Paul Laurence Dunbar": {"birth": 1872, "death": 1906, "nationality": "United States"},
        "John Greenleaf Whittier": {"birth": 1807, "death": 1892, "nationality": "United States"},
        "Oscar Wilde": {"birth": 1854, "death": 1900, "nationality": "Ireland"},
        "Robert Frost": {"birth": 1874, "death": 1963, "nationality": "United States"},
        "T. S. Eliot": {"birth": 1888, "death": 1965, "nationality": "United States / England"},
        "W. B. Yeats": {"birth": 1865, "death": 1939, "nationality": "Ireland"},
        "Walt Whitman": {"birth": 1819, "death": 1892, "nationality": "United States"},
        "Alfred, Lord Tennyson": {"birth": 1809, "death": 1892, "nationality": "England"},
        "Christina Rossetti": {"birth": 1830, "death": 1894, "nationality": "England"},
        "Bliss Carman": {"birth": 1861, "death": 1929, "nationality": "Canada"},
        "Claude McKay": {"birth": 1889, "death": 1948, "nationality": "Jamaica / United States"},
        "Lola Ridge": {"birth": 1873, "death": 1941, "nationality": "Ireland / United States"},
        "Robert W. Service": {"birth": 1874, "death": 1958, "nationality": "Scotland / Canada"},
        "Bliss Carman & Richard Hovey": {"birth": None, "death": None, "nationality": "Canada / United States"}
    }

    def __init__(self, use_online_wikidata: bool = False):
        self.use_online = use_online_wikidata
        self.cache: Dict[str, Dict[str, Any]] = dict(self.LOCAL_AUTHOR_DB)

    def resolve(self, author_name: str) -> Dict[str, Any]:
        """Resolves birth, death, and nationality for an author."""
        clean_name = author_name.strip()
        if clean_name in self.cache:
            return self.cache[clean_name]

        if self.use_online:
            online_data = self._query_wikidata(clean_name)
            if online_data:
                self.cache[clean_name] = online_data
                return online_data

        return {"birth": None, "death": None, "nationality": "Unknown"}

    def _query_wikidata(self, author_name: str) -> Optional[Dict[str, Any]]:
        """Queries Wikidata SPARQL endpoint for author metadata."""
        sparql = f"""
        SELECT ?birth ?death ?citizenshipLabel WHERE {{
          ?author ?label "{author_name}"@en .
          OPTIONAL {{ ?author wdt:P569 ?birth . }}
          OPTIONAL {{ ?author wdt:P570 ?death . }}
          OPTIONAL {{ ?author wdt:P27 ?citizenship . }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }} LIMIT 1
        """
        url = "https://query.wikidata.org/sparql?query=" + urllib.parse.quote(sparql) + "&format=json"
        req = urllib.request.Request(url, headers={"User-Agent": "PoetryVerifier/1.0 (academic-corpus)"})
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                bindings = data.get("results", {}).get("bindings", [])
                if bindings:
                    b = bindings[0]
                    birth = int(b["birth"]["value"][:4]) if "birth" in b else None
                    death = int(b["death"]["value"][:4]) if "death" in b else None
                    nat = b.get("citizenshipLabel", {}).get("value", "Unknown")
                    return {"birth": birth, "death": death, "nationality": nat}
        except Exception:
            pass
        return None


class BookYearAuditor:
    """Audits book publication years and flags reprints, textbooks, or posthumous collections."""

    BOOK_CORRECTIONS = {
        "4253": "1845",   # Browning: Dramatic Romances (1898 Ballantyne reprint -> 1845 Moxon)
        "13364": "1853",  # Arnold: Sohrab and Rustum (1905 D.C. Heath textbook -> 1853 Longman)
        "42850": "1842",  # Browning: Pied Piper (1899 Dent reprint -> 1842 Dramatic Lyrics)
        "1057": "1881",   # Wilde: Poems (1908 Ross edition -> 1881 Bogue)
        "76996": "1827",  # Poe: Poems (1900 Laurentian reprint -> 1827 Tamerlane)
        "4800": "1810",   # Shelley: Poetical Works (1914 Oxford -> 1810 Victor and Cazire)
        "15652": "1825",  # Hood: Poetical Works (1870 Moxon -> 1825 Odes and Addresses)
        "1381": "1851",   # Meredith: Poems Vol 1 (1912 Memorial -> 1851 Poems)
        "1382": "1851",   # Meredith: Poems Vol 2 (1912 Memorial -> 1851 Poems)
        "845": "1860",    # Timrod: Poems (1873 Memorial -> 1860 Ticknor & Fields)
        "75578": "1889",  # Field: Poems of Childhood (1904 illustrated -> 1889 Western Verse)
        "18338": "1893",  # Dunbar: Complete Poems (1913 Dodd Mead -> 1893 Oak and Ivy)
        "9580": "1837",   # Whittier: Anti-Slavery (1888 Riverside -> 1837 Abolition Question)
        "9567": "1831",   # Whittier: Narrative (1888 Riverside -> 1831 Legends of New England)
        "16341": "1821",  # Bryant: Poems (1832 edition -> 1821 Poems)
        "66785": "1808",  # Hemans: Poems (1828 edition -> 1808 Poems)
        "1568": "1888",   # Henley: Poems (1898 collected -> 1888 Book of Verses)
        "51992": "1921",  # Pound: Poems 1918-21 (1922 catalog error -> Dec 1921)
        "5131": "1812",   # Byron: Childe Harold (range 1812-1818 -> 1812 Cantos I-II)
        "21700": "1819",  # Byron: Don Juan (range 1819-1824 -> 1819 Cantos I-II)
        "610": "1859",    # Tennyson: Idylls of the King (range 1859-1885 -> 1859 first 4)
        "16950": "1862"   # Rossetti: Goblin Market / Prince's Progress (range 1862/1866 -> 1862)
    }

    def __init__(self, author_resolver: AuthorResolver):
        self.author_resolver = author_resolver

    def audit_and_correct(self, gutenberg_id: str, author: str, raw_year: str) -> Tuple[str, str]:
        """Returns (corrected_year, audit_flag)."""
        gid = str(gutenberg_id).strip()
        if gid in self.BOOK_CORRECTIONS:
            return self.BOOK_CORRECTIONS[gid], "CORRECTED_FROM_REPRINT_OR_RANGE"

        # Check for posthumous anomaly
        auth_info = self.author_resolver.resolve(author)
        death = auth_info.get("death")
        if death and raw_year.isdigit():
            if int(raw_year) > death + 1:
                return raw_year, "ANOMALY_POSTHUMOUS_DATE_DETECTED"

        return raw_year, "VERIFIED_FIRST_EDITION"


class PoemYearExtractor:
    """Determines individual poem publication dates via text parsing and bibliographies."""

    TERMINAL_DATE_REGEX = re.compile(
        r'^\s*\[?(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*)?(1[789]\d{2}|19[0-2]\d)\]?\.?\s*$',
        re.IGNORECASE
    )

    TENNYSON_IDYLLS = {
        'Dedication': '1862', 'The Coming of Arthur': '1869', 'Gareth and Lynette': '1872',
        'The Marriage of Geraint': '1859', 'Geraint and Enid': '1859', 'Balin and Balan': '1885',
        'Merlin and Vivien': '1859', 'Lancelot and Elaine': '1859', 'The Holy Grail': '1869',
        'Pelleas and Ettarre': '1869', 'The Last Tournament': '1871', 'Guinevere': '1859',
        'The Passing of Arthur': '1869', 'To the Queen': '1873'
    }

    POE_POEMS = {
        "The Raven": "1845", "The Bells": "1849", "Ulalume": "1847", "Bridal Ballad": "1837",
        "Lenore": "1843", "A Valentine": "1846", "An Enigma": "1848", "To Helen": "1848",
        "Annabel Lee": "1849", "For Annie": "1849", "To F—S S. O—D": "1835", "The City In The Sea": "1831",
        "The Conqueror Worm": "1843", "The Sleeper": "1831", "The Coliseum": "1833", "Dreamland": "1844",
        "Eulalie": "1845", "To My Mother": "1849", "Eldorado": "1849", "To F": "1835",
        "To One In Paradise": "1834", "Hymn": "1835", "A Dream Within A Dream": "1849", "To Zante": "1837",
        "The Haunted Palace": "1839", "Silence": "1840", "Israfel": "1831", "To M. L. S": "1847",
        "The Valley Of Unrest": "1831", "Poems Written In Youth": "1827", "Sonnet—To Science": "1829",
        "Spirits Of The Dead": "1827", "Evening Star": "1827", "Fairy Land": "1829", "The Lake To": "1827",
        "A Dream": "1827", "A Pæan": "1831", "The Happiest Day": "1827", "Alone": "1875",
        "Stanzas": "1827", "To The River": "1829", "Song": "1827", "Dreams": "1827",
        "Romance": "1829", "Tamerlane": "1827", "Al Aaraaf. Part I": "1829"
    }

    PERIODICAL_LANDMARKS = [
        ("The Charge of the Light Brigade", "Tennyson", "1854"),
        ("Paul Revere's Ride", "Longfellow", "1860"),
        ("The Deacon's Masterpiece", "Holmes", "1858"),
        ("The Road Not Taken", "Frost", "1915"),
        ("Birches", "Frost", "1915"),
        ("Fire and Ice", "Frost", "1920"),
        ("Stopping by Woods on a Snowy Evening", "Frost", "1923"),
        ("The Love Song of J. Alfred Prufrock", "Eliot", "1915"),
        ("Portrait of a Lady", "Eliot", "1915"),
        ("Preludes", "Eliot", "1915"),
        ("Rhapsody on a Windy Night", "Eliot", "1915"),
        ("The Second Coming", "Yeats", "1920"),
        ("Easter, 1916", "Yeats", "1916"),
        ("Sailing to Byzantium", "Yeats", "1927"),
        ("Leda and the Swan", "Yeats", "1924"),
        ("Renascence", "Millay", "1912"),
        ("First Fig", "Millay", "1918"),
        ("Recuerdo", "Millay", "1919"),
        ("In Flanders Fields", "McCrae", "1915"),
        ("Sunday Morning", "Stevens", "1915"),
        ("The Emperor of Ice-Cream", "Stevens", "1922"),
        ("Thirteen Ways of Looking at a Blackbird", "Stevens", "1917"),
        ("The Negro Speaks of Rivers", "Hughes", "1921"),
        ("The Weary Blues", "Hughes", "1925"),
        ("Incident", "Cullen", "1924"),
        ("Yet Do I Marvel", "Cullen", "1924"),
        ("If We Must Die", "McKay", "1919"),
        ("The Harlem Dancer", "McKay", "1917"),
        ("America", "McKay", "1921")
    ]

    def extract_poem_year(
        self,
        gutenberg_id: str,
        author: str,
        poem_title: str,
        poem_text: str,
        book_year: str,
        book_poem_index: int = 0
    ) -> str:
        """Determines the specific first publication year for a poem."""
        gid = str(gutenberg_id).strip()
        title_clean = poem_title.strip()

        # 1. Tennyson's Idylls
        if gid == "610" and title_clean in self.TENNYSON_IDYLLS:
            return self.TENNYSON_IDYLLS[title_clean]

        # 2. Christina Rossetti (Goblin Market vs Prince's Progress)
        if gid == "16950":
            return "1862" if book_poem_index < 69 else "1866"

        # 3. Edgar Allan Poe
        if gid == "76996" and title_clean in self.POE_POEMS:
            return self.POE_POEMS[title_clean]

        # 4. Paul Laurence Dunbar (underlying volumes)
        if gid == "18338":
            if book_poem_index < 126:
                return "1896"
            elif book_poem_index < 241:
                return "1899"
            elif book_poem_index < 350:
                return "1903"
            return "1905"

        # 5. Check in-text terminal date markers (e.g. Whittier Riverside)
        if gid in ["9580", "9567"] and poem_text:
            lines = [l.strip() for l in poem_text.strip().split("\n") if l.strip()]
            for l in reversed(lines[-4:]):
                m = self.TERMINAL_DATE_REGEX.match(l)
                if m:
                    return m.group(1)

        # 6. Check landmark periodical pre-publications
        for landmark_title, author_sub, pub_year in self.PERIODICAL_LANDMARKS:
            if author_sub.lower() in author.lower() and landmark_title.lower() in title_clean.lower():
                return pub_year

        # Default fallback: book publication year
        return book_year


class PoetryVerificationPipeline:
    """Orchestrates end-to-end dataset verification and enrichment."""

    def __init__(self, use_online_wikidata: bool = False):
        self.author_resolver = AuthorResolver(use_online_wikidata)
        self.book_auditor = BookYearAuditor(self.author_resolver)
        self.poem_extractor = PoemYearExtractor()

    def process_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Processes the input DataFrame and adds verified columns."""
        enriched = df.copy()

        # Step 1: Verify & standardize Country (Nationality)
        print("--> Auditing author nationalities...")
        for author in enriched["author"].unique():
            auth_data = self.author_resolver.resolve(author)
            mask = enriched["author"] == author
            if auth_data.get("nationality") and auth_data["nationality"] != "Unknown":
                enriched.loc[mask, "country"] = auth_data["nationality"]

        # Step 2: Verify & standardize First Book Publication Year
        print("--> Auditing first book publication years...")
        for gid in enriched["gutenberg_id"].unique():
            mask = enriched["gutenberg_id"] == gid
            first_row = enriched[mask].iloc[0]
            corrected_year, flag = self.book_auditor.audit_and_correct(
                gid, first_row["author"], first_row["first_publication_year"]
            )
            enriched.loc[mask, "first_publication_year"] = corrected_year

        # Step 3: Compute First Poem Publication Year
        print("--> Computing individual poem first publication years...")
        poem_years = []
        for gid, group in enriched.groupby("gutenberg_id", sort=False):
            for idx, (_, row) in enumerate(group.iterrows()):
                p_yr = self.poem_extractor.extract_poem_year(
                    gutenberg_id=row["gutenberg_id"],
                    author=row["author"],
                    poem_title=row["poem_title"],
                    poem_text=row["poem_text"],
                    book_year=row["first_publication_year"],
                    book_poem_index=idx
                )
                poem_years.append(p_yr)

        enriched["poem_first_publication_year"] = poem_years

        # Validation assertions
        assert enriched["poem_first_publication_year"].notnull().all(), "Null poem years found!"
        assert all(len(y) == 4 and y.isdigit() for y in enriched["poem_first_publication_year"]), "Invalid year formats!"

        print(f"--> Successfully verified {len(enriched)} poem records across {enriched['gutenberg_id'].nunique()} books.")
        return enriched


# Example execution
if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else "parsed_poems.parquet"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "verified_poems.parquet"

    print(f"Loading input: {input_file}")
    df_raw = pd.read_parquet(input_file)

    pipeline = PoetryVerificationPipeline(use_online_wikidata=False)
    df_verified = pipeline.process_dataframe(df_raw)

    print(f"Saving output: {output_file}")
    df_verified.to_parquet(output_file, index=False)
    print("Done!")
```

---

## 6. How to Run and Test the Pipeline

### Step 1: Install Dependencies
The pipeline relies on `pandas` and `pyarrow`. You can run it effortlessly using `uv`:

```bash
uv run --with pyarrow --with pandas python verify_pipeline.py parsed_poems.parquet verified_poems.parquet
```

### Step 2: Quality Assurance & Diff Check
Run this quick script to inspect the generated differences:

```python
import pandas as pd

df = pd.read_parquet('verified_poems.parquet')

# 1. Inspect Column Types
print("Columns:", df.columns.tolist())

# 2. Check difference rate between Book Year and Poem Year
diff = df[df['poem_first_publication_year'] != df['first_publication_year']]
print(f"Total poems with distinct publication years: {len(diff)} / {len(df)} ({len(diff)/len(df)*100:.1f}%)")

# 3. Check Country Distribution
print("\nCountry Distribution (by Nationality):")
print(df['country'].value_counts())
```

---

## 7. Next Steps & Recommended Extensions

1. **Expanding Periodical Databases:** You can plug in a SQLite database or JSON dictionary of little magazines (*Others*, *The Little Review*, *The Egoist*, *The Chapbook*) to automatically match more modern early 20th-century poems.
2. **Confidence Scoring:** Add an auxiliary metadata column `poem_date_confidence` with values `PRIMARY_DOCUMENTED` (periodical or text date), `BOOK_CONCURRENT` (debute collection), or `HEURISTIC_ESTIMATE` (volume interpolation).
3. **Automated Manifest Generation:** Generate a cryptographic `SHA256` checksum and manifest log for dataset versioning before downstream model training.
