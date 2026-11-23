#!/usr/bin/env python3
"""Generate structured artifact and CSV catalog for all 855 poems shorter than 50 words."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PARQUET_PATH = ROOT / "data/corpus/parsed_poems.parquet"
CSV_PATH = ROOT / "data/reports/poems_shorter_than_50_words.csv"
ARTIFACT_PATH = Path("/var/home/nir/.gemini/antigravity-cli/brain/05587a0f-8738-4d56-9a31-1fdd30172ca6/poems_shorter_than_50_words.md")

def count_words(t: str) -> int:
    return len(str(t or "").split())

def main():
    df = pd.read_parquet(PARQUET_PATH)
    df["word_count"] = df["poem_text"].apply(count_words)
    short_df = df[df["word_count"] < 50].copy()
    short_df = short_df.sort_values(by=["word_count", "author", "poem_title"]).reset_index(drop=True)

    # Export CSV
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    short_df[["word_count", "author", "poem_title", "first_publication_year", "title", "gutenberg_id", "poem_text"]].to_csv(CSV_PATH, index=False)

    n_short = len(short_df)
    total_short_words = short_df["word_count"].sum()
    pct_corpus = (n_short / len(df)) * 100
    pct_words = (total_short_words / df["word_count"].sum()) * 100
    avg_words = short_df["word_count"].mean()

    lines = []
    lines.append(f"# Complete Catalog of Historical Poems Shorter than 50 Words (N = {n_short})\n")
    lines.append("> [!NOTE]")
    lines.append(f"> In the historical English poetry corpus (1798–1929, {len(df):,} poems), exactly **{n_short} poems ({pct_corpus:.2f}%)** contain **fewer than 50 words**. Collectively, they encompass **{total_short_words:,} words ({pct_words:.2f}% of corpus words)** with an average length of **{avg_words:.1f} words**. In Phase 1 of the upgraded pipeline, all {n_short} poems are preserved **100% whole and intact** without segmentation.\n")

    lines.append("## 1. Top Authors of Ultra-Short Verse\n")
    lines.append("| Author | Poems (< 50w) | % of Cohort | Primary Poetic Form & Stylistic Character |")
    lines.append("| :--- | :---: | :---: | :--- |")
    forms = {
        "Emily Dickinson": "Gnomic quatrains, epigrammatic nature & metaphysical miniatures",
        "Edward Lear": "Five-line anapestic nonsense limericks (*A Book of Nonsense*, 1846)",
        "Walt Whitman": "Inscriptions, philosophical epigraphs, short wartime observations",
        "Percy Bysshe Shelley": "Posthumous poetic fragments, brief meditations, classical epigrams",
        "Sara Teasdale": "Minimalist lyric fragments, song epigraphs, romantic miniatures",
        "Adelaide Crapsey": "Invented the American Cinquain (exact 22-syllable 5-line verse)",
        "Countee Cullen": "Harlem Renaissance epigrams, epitaphs, social quatrains",
        "W. B. Yeats": "Short Celtic Twilight & early Modernist gnomic reflections",
        "Langston Hughes": "Blues couplets, Harlem street vignettes, folk epigrams",
        "Paul Laurence Dunbar": "Dialect miniatures, short prayer couplets, gnomic quatrains",
        "Ezra Pound": "Pioneering Imagist miniatures (e.g. *In a Station of the Metro*)",
        "Edna St. Vincent Millay": "Sharp satirical couplets, epigrammatic feminist lyrics",
        "Robert Louis Stevenson": "Child's garden quatrains and brief moral rhymes",
        "Dorothy Parker": "Satirical epigrams, cynical romantic couplets",
        "Wallace Stevens": "Early Modernist meditative couplets and abstract vignettes",
    }

    author_counts = short_df["author"].value_counts()
    for auth, count in author_counts.head(15).items():
        desc = forms.get(auth, "Short lyric poetry and epigrammatic verse")
        pct = (count / len(short_df)) * 100
        lines.append(f"| **{auth}** | **{count}** | {pct:.1f}% | {desc} |")

    lines.append("\n---\n")
    lines.append("## 2. Formal Traditions Among Ultra-Short Historical Poems\n")
    lines.append("1. **The American Cinquain (Adelaide Crapsey, 40 poems)**: Inspired by Japanese haiku and tanka, Crapsey established a strict 5-line, 22-syllable accentual pattern (2-4-6-8-2 syllables), producing compressed crystalline lyrics (15–30 words).")
    lines.append("2. **The Victorian Nonsense Limerick (Edward Lear, 113 poems)**: Fixed 5-line anapestic meter (*AABBA*) creating whimsical caricatures in *A Book of Nonsense* (1846).")
    lines.append("3. **The Dickinsonian Gnomic Quatrain (Emily Dickinson, 218 poems)**: Highly compressed common-meter ballads distilling mortality, faith, ecstasy, and nature into 15–45 words.")
    lines.append("4. **The Romantic Fragment (Percy Bysshe Shelley, 61 poems)**: Visionary poetic bursts and unfinished lyric sketches left at his 1822 death and published in *Posthumous Poems* (1824).")
    lines.append("5. **Pioneering Imagism (Ezra Pound & Wallace Stevens)**: Modernist stripping of rhetorical ornament in favor of direct sensory presentation.")
    lines.append("6. **Harlem Renaissance Epigrams (Countee Cullen & Langston Hughes)**: Sharp social couplets confronting racial injustice, mortality, and modern urban identity.\n")

    lines.append("---\n")
    lines.append(f"## 3. Complete Census Table of All {n_short} Poems (< 50 Words)\n")
    lines.append("| # | Words | Title | Author | Year | Source Collection | Text / Opening Verse |")
    lines.append("| :---: | :---: | :--- | :--- | :---: | :--- | :--- |")

    for idx, r in short_df.iterrows():
        raw_snippet = str(r["poem_text"]).replace("\n", " / ").replace("|", "&#124;").strip()
        snippet = raw_snippet[:100] + ("..." if len(raw_snippet) > 100 else "")
        title = str(r["poem_title"]).replace("|", "&#124;").strip()
        auth = str(r["author"]).replace("|", "&#124;").strip()
        yr = str(r["first_publication_year"]).strip()
        coll = str(r["title"]).replace("|", "&#124;").strip()
        wc = r["word_count"]
        lines.append(f"| {idx+1} | **{wc}** | {title} | {auth} | {yr} | {coll} | `{snippet}` |")

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated artifact at {ARTIFACT_PATH} ({ARTIFACT_PATH.stat().st_size:,} bytes, {len(lines)} lines)")

if __name__ == "__main__":
    main()
