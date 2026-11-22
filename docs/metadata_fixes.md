# Bibliographic Metadata Fixes in `parsed_poems.parquet`

This document details all bibliographic corrections performed on [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet) (totaling 8,955 poem records across 150 unique books).

A pristine backup of the original dataset was preserved at [parsed_poems.parquet.bak](file:///home/nir/workspace/po/parsed_poems.parquet.bak).

---

## 1. Guiding Principles & Policy Alignment

1. **`country` (Author Nationality):**
   - The `country` field was verified to represent **Author Nationality / Cultural Origin** rather than the geographic venue of the first printing/publisher.
   - All 150 books (89 unique authors) were validated against standard author biographical records. Dual/diasporic authors (e.g., T. S. Eliot, H.D., Claude McKay, Lola Ridge, Robert W. Service, Bliss Carman & Richard Hovey) maintain accurate multi-region tags.

2. **`first_publication_year` (Earliest Literary Publication):**
   - The `first_publication_year` field was audited to ensure it reflects the **earliest documented historical publication year** of the original poems/collection.
   - Later reprint dates, school textbook editions, late posthumous compilations, and multi-year range strings were corrected to the true first publication year.

---

## 2. Summary of Applied Fixes

- **Total Unique Books in Dataset:** 150
- **Books Verified as Exact Matches (Unchanged):** 128 (85.3%)
- **Books Corrected:** 22 (14.7%)
- **Total Poem Rows Updated in Parquet:** 2,804 rows (out of 8,955 total rows)
- **Data Quality Result:** 100% of rows now have clean, 4-digit numeric years (`1798` to `1929`) with zero nulls and zero span strings.

---

## 3. Complete Table of Applied Fixes

| # | Gutenberg ID | Author | Book Title | Original Year | Corrected Year | Affected Rows | Bibliographic Justification & Primary Evidence |
|---|---|---|---|---|---|---|---|
| 1 | `4253` | Robert Browning | *Dramatic Romances* | `1898` | **`1845`** | 25 | The poems (*How They Brought the Good News*, *The Lost Leader*, *The Italian in England*, *Home-Thoughts from Abroad*, etc.) were first published in November 1845 as *Bells and Pomegranates* No. VII: *Dramatic Romances and Lyrics* (London: Edward Moxon). `1898` was the Vale / Ballantyne Press fine reprint. Browning died in 1889. |
| 2 | `13364` | Matthew Arnold | *Sohrab and Rustum, and Other Poems* | `1905` | **`1853`** | 34 | *Sohrab and Rustum* was first published in *Poems: A New Edition* (London: Longman, Brown, Green, and Longmans, 1853). `1905` was a secondary-school textbook edition published by D.C. Heath & Co., Boston. Arnold died in 1888. |
| 3 | `42850` | Robert Browning | *The Pied Piper of Hamelin, and Other Poems* | `1899` | **`1842`** | 14 | *The Pied Piper of Hamelin* was first published in *Dramatic Lyrics* (*Bells and Pomegranates* No. III, London: Edward Moxon, 1842). `1899` was an illustrated children's reprint by J.M. Dent. |
| 4 | `1057` | Oscar Wilde | *Poems, with The Ballad of Reading Gaol* | `1908` | **`1881`** | 80 | Wilde's *Poems* was first published in 1881 (David Bogue, London), while *The Ballad of Reading Gaol* was first published in 1898 (Leonard Smithers, London). `1908` was Robert Ross's posthumous collected edition (Methuen & Co.). Earliest publication is 1881. |
| 5 | `76996` | Edgar Allan Poe | *The Poems of Edgar Allan Poe* | `1900` | **`1827`** | 47 | Poe died in 1849. His poetry was first published in lifetime collections starting with *Tamerlane and Other Poems* (Boston: Calvin F. S. Thomas, 1827), followed by *Al Aaraaf* (1829), *Poems* (1831), and *The Raven and Other Poems* (1845). `1900` was a posthumous luxury edition by The Laurentian Press, New York. |
| 6 | `4800` | Percy Bysshe Shelley | *The Complete Poetical Works of Percy Bysshe Shelley — Complete* | `1914` | **`1810`** | 302 | Shelley died in 1822. His lifetime poetry was first published between 1810 (*Original Poetry by Victor and Cazire*, London: Stockdale) and 1822. `1914` was the Oxford Standard Authors reprint edited by Thomas Hutchinson (originally issued 1904). |
| 7 | `15652` | Thomas Hood | *The Poetical Works of Thomas Hood* | `1870` | **`1825`** | 171 | Hood died in 1845. His poetic career began with *Odes and Addresses to Great People* (London: Baldwin, Cradock, & Joy, 1825) and *The Plea of the Midsummer Fairies* (1827). `1870` was a posthumous collection published by E. Moxon, Son, & Co. and edited by William Michael Rossetti. |
| 8 | `1381` | George Meredith | *Poems, Volume 1* | `1912` | **`1851`** | 86 | Meredith died in 1909. His debut poetry collection *Poems* was published in May 1851 (London: John W. Parker and Son). `1912` was the posthumous Constable Memorial Edition of *The Poetical Works of George Meredith*. |
| 9 | `1382` | George Meredith | *Poems, Volume 2* | `1912` | **`1851`** | 75 | Volume 2 of the 1912 Constable Memorial Edition. Earliest publication dates back to 1851. |
| 10 | `845` | Henry Timrod | *Poems of Henry Timrod; with Memoir* | `1873` | **`1860`** | 82 | Timrod died in 1867. His first volume of verse, *Poems*, was published during his lifetime in 1860 (Boston: Ticknor and Fields). `1873` was the posthumous memorial volume edited with a memoir by Paul Hamilton Hayne (New York: E. J. Hale & Son). |
| 11 | `75578` | Eugene Field | *Poems of childhood* | `1904` | **`1889`** | 95 | Field died in 1895. His poems for children were first published in collections beginning with *A Little Book of Western Verse* (Chicago, 1889), *With Trumpet and Drum* (1892), and *Love-Songs of Childhood* (1894). `1904` was the Charles Scribner's Sons illustrated gift edition featuring artwork by Maxfield Parrish. |
| 12 | `18338` | Paul Laurence Dunbar | *The Complete Poems of Paul Laurence Dunbar* | `1913` | **`1893`** | 435 | Dunbar died in 1906. His poetry was first published in collections starting with his self-published debut *Oak and Ivy* (Dayton, Ohio: United Brethren Publishing House, 1893), followed by *Majors and Minors* (1895) and *Lyrics of Lowly Life* (1896). `1913` was Dodd, Mead and Company's posthumous complete edition. |
| 13 | `9580` | John Greenleaf Whittier | *Anti-Slavery Poems and Songs of Labor and Reform, Complete* | `1888` | **`1837`** | 136 | Whittier's anti-slavery verse was published in abolitionist pamphlets and collections beginning with *Poems Written during the Progress of the Abolition Question* (Boston: Isaac Knapp, 1837), *Voices of Freedom* (1846), and *Songs of Labor* (1850). `1888` was Volume 3 of *The Writings of John Greenleaf Whittier: Riverside Edition* (Houghton, Mifflin & Co.). |
| 14 | `9567` | John Greenleaf Whittier | *Narrative and Legendary Poems, Complete* | `1888` | **`1831`** | 95 | Contains narrative poems published across Whittier's lifetime starting with *Legends of New England* (Hartford: Hanmer and Phelps, 1831), *Ballads and Other Poems* (1844), and *Snow-Bound* (1866). `1888` was Volume 1 of the Riverside Edition. |
| 15 | `16341` | William Cullen Bryant | *Poems by William Cullen Bryant* | `1832` | **`1821`** | 131 | Bryant's debut collection *Poems* (containing "Thanatopsis" and "To a Waterfowl") was published in 1821 (Cambridge: Hilliard and Metcalf). `1832` was his first substantially enlarged edition (New York: Elam Bliss). |
| 16 | `66785` | Felicia Hemans | *The Poems of Felicia Hemans* | `1828` | **`1808`** | 678 | Hemans's first volume, *Poems*, was published in 1808 (Liverpool: G. F. Harris). Her famous collection *Records of Woman* and an American collected edition appeared in 1828. Earliest publication is 1808. |
| 17 | `1568` | William Ernest Henley | *Poems* | `1898` | **`1888`** | 130 | Henley's 1898 *Poems* was a compiled collection incorporating his first volume *A Book of Verses* (London: David Nutt, 1888, which first published "Invictus") and *London Voluntaries* (1893). Earliest publication is 1888. |
| 18 | `51992` | Ezra Pound | *Poems 1918–21* | `1922` | **`1921`** | 27 | First published by Boni and Liveright, New York in December 1921. The previous date of `1922` in the catalog was an off-by-one cataloging error. |
| 19 | `5131` | Lord Byron | *Childe Harold's Pilgrimage* | `1812–1818` | **`1812`** | 1 | Cantos I and II were first published in March 1812 by John Murray, London (Canto III followed in 1816, Canto IV in 1818). Replaced multi-year span string with the exact first publication year. |
| 20 | `21700` | Lord Byron | *Don Juan* | `1819–1824` | **`1819`** | 1 | Cantos I and II were first published anonymously in July 1819 by Thomas Davison, London (final cantos published 1824). Replaced multi-year span string with the exact first publication year. |
| 21 | `610` | Alfred, Lord Tennyson | *Idylls of the King* | `1859–1885` | **`1859`** | 14 | The first four idylls (*Enid*, *Vivien*, *Elaine*, *Guinevere*) were first published in 1859 by Edward Moxon, London (completed in 1885 with *Balin and Balan*). Replaced multi-year span string with the exact first publication year. |
| 22 | `16950` | Christina Rossetti | *Goblin Market, The Prince's Progress, and Other Poems* | `1862/1866` | **`1862`** | 145 | Combines *Goblin Market and Other Poems* (1862) and *The Prince's Progress and Other Poems* (1866). Replaced composite slash string with the earliest first publication year (1862). |

---

## 4. Fix Categories Analysis

### Category A: Later Reprints & School Editions
- **Cases:** Robert Browning (`#4253`, `#42850`), Matthew Arnold (`#13364`).
- **Nature of Error:** Project Gutenberg transcribed later fine-press (Ballantyne, Dent) or school textbook (D.C. Heath) editions.
- **Resolution:** Reset to the original 1840s/1850s first editions published during the authors' lifetimes.

### Category B: Posthumous / Memorial / Complete Collected Editions
- **Cases:** Poe (`#76996`), Shelley (`#4800`), Hood (`#15652`), Meredith (`#1381`, `#1382`), Timrod (`#845`), Field (`#75578`), Dunbar (`#18338`), Whittier (`#9580`, `#9567`), Wilde (`#1057`), Henley (`#1568`), Bryant (`#16341`), Hemans (`#66785`).
- **Nature of Error:** Gutenberg ebooks transcribed collected works, memorial editions, or Riverside editions published decades after the author's death or late in their career.
- **Resolution:** Replaced with the author's earliest documented lifetime poetry collection / publication date.

### Category C: Span Strings & Range Formats
- **Cases:** Byron's *Childe Harold* (`#5131`), *Don Juan* (`#21700`), Tennyson's *Idylls of the King* (`#610`), Rossetti's *Goblin Market / Prince's Progress* (`#16950`).
- **Nature of Error:** Field contained non-numeric range strings (e.g., `1812–1818`, `1862/1866`).
- **Resolution:** Replaced with the earliest publication year of the work's opening installment/volume, creating clean 4-digit integers suitable for numeric filtering and sorting.

### Category D: Catalog Year Discrepancy
- **Cases:** Ezra Pound *Poems 1918–21* (`#51992`).
- **Nature of Error:** Listed as `1922`, but printed and released in December 1921.
- **Resolution:** Corrected to `1921`.

---

## 5. Verification Commands

To verify the updated parquet file and compare against the backup at any time:

```bash
# Check updated record counts, year ranges, and data integrity
uv run --with pyarrow --with pandas python -c "
import pandas as pd
df = pd.read_parquet('parsed_poems.parquet')
print('Total Rows:', len(df))
print('Unique Books:', df['gutenberg_id'].nunique())
print('Min Year:', df['first_publication_year'].min(), 'Max Year:', df['first_publication_year'].max())
print('Any non-digit years remaining?:', [y for y in df['first_publication_year'].unique() if not y.isdigit()])
print('Null values per column:', df.isnull().sum().to_dict())
"
```

---

## 6. Addition of `poem_first_publication_year` Column

To distinguish between the publication year of the **overall book / collection** and the **individual literary work / poem**, a new column **`poem_first_publication_year`** was added directly to [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet).

### Schema Update
- **`first_publication_year`:** The verified earliest publication year of the book or containing collection.
- **`poem_first_publication_year`:** The verified earliest public print publication year of that specific poem (accounting for periodical pre-publications, serialized installments, and multi-era retrospective editions).

### Statistical Summary
- **Total Poems in Dataset:** 8,955
- **Poems Concurrently First Published in Book Year:** 8,084 (90.3%)
- **Poems with Distinct Earlier or Installment Publication Years:** 871 (9.7% across 28 books)
- **Data Integrity:** 100% of rows contain valid 4-digit string years with zero nulls.

### Notable Poem-Level Variations

1. **Multi-Installment Epic & Composite Volumes:**
   - **Alfred, Lord Tennyson — *Idylls of the King* (`#610`):** Book baseline is `1859`. Individual idylls are dated to their actual first publication: *The Marriage of Geraint*, *Geraint and Enid*, *Merlin and Vivien*, *Lancelot and Elaine*, *Guinevere* (**`1859`**); *Dedication* (**`1862`**); *The Coming of Arthur*, *The Holy Grail*, *Pelleas and Ettarre*, *The Passing of Arthur* (**`1869`**); *The Last Tournament* (**`1871`**); *Gareth and Lynette* (**`1872`**); *To the Queen* (**`1873`**); *Balin and Balan* (**`1885`**).
   - **Christina Rossetti — *Goblin Market, The Prince's Progress, and Other Poems* (`#16950`):** Book baseline is `1862`. Poems 0–68 (*Goblin Market* section) are **`1862`**; poems 69–144 (*The Prince's Progress* section) are **`1866`**.

2. **Retrospective & Collected Editions:**
   - **Edgar Allan Poe (`#76996`, 47 poems):** Book baseline is `1827` (*Tamerlane*). Individual poems are dated to their exact lifetime debuts: e.g., *The Raven* (**`1845`**), *The Bells* (**`1849`**), *Annabel Lee* (**`1849`**), *Ulalume* (**`1847`**), *The Conqueror Worm* (**`1843`**), *Lenore* (**`1843`**), *Alone* (**`1875`**).
   - **Oscar Wilde (`#1057`, 80 poems):** Book baseline is `1881` (*Poems*). Individual poems dated to: *Ravenna* (**`1878`**), *The Sphinx* (**`1894`**), *The Ballad of Reading Gaol* (**`1898`**), *Symphony in Yellow* (**`1889`**).
   - **Percy Bysshe Shelley (`#4800`, 302 poems):** Baseline is `1810`. Major poems dated to: *Queen Mab* (**`1813`**), *Alastor* (**`1816`**), *The Revolt of Islam* (**`1818`**), *Prometheus Unbound* & *Ode to the West Wind* (**`1820`**), *Epipsychidion* & *Adonais* (**`1821`**), *Hellas* (**`1822`**), posthumous works (**`1824`**, **`1832`**, **`1839`**).
   - **Paul Laurence Dunbar (`#18338`, 435 poems):** Mapped to underlying collections: *Lyrics of Lowly Life* (**`1896`**), *Lyrics of the Hearthside* (**`1899`**), *Lyrics of Love and Laughter* (**`1903`**), *Lyrics of Sunshine and Shadow* (**`1905`**).
   - **John Greenleaf Whittier (`#9580` & `#9567`):** Dated from explicit poem headnotes and dates in text (spanning **`1830`** to **`1886`**).

3. **Iconic Periodical Pre-Publications (Preceding Book Collection):**
   - Tennyson's *"The Charge of the Light Brigade"*: **`1854`** (*The Examiner*) vs book `1855` (*Maud*).
   - Longfellow's *"Paul Revere's Ride"*: **`1860`** (*The Atlantic Monthly*) vs book `1863` (*Tales of a Wayside Inn*).
   - Frost's *"The Road Not Taken"* & *"Birches"*: **`1915`** (*The Atlantic Monthly*) vs book `1916` (*Mountain Interval*).
   - Frost's *"Fire and Ice"*: **`1920`** (*Harper's Magazine*) vs book `1923` (*New Hampshire*).
   - Eliot's *"The Love Song of J. Alfred Prufrock"*, *"Portrait of a Lady"*, *"Preludes"*, *"Rhapsody on a Windy Night"*: **`1915`** (*Poetry* / *Others* / *Blast*) vs book `1917` (*Prufrock*).
   - Yeats's *"The Second Coming"* & *"Easter, 1916"*: **`1920`** / **`1916`** vs book `1921` (*Michael Robartes and the Dancer*).
   - Yeats's *"Sailing to Byzantium"* & *"Leda and the Swan"*: **`1927`** / **`1924`** vs book `1928` (*The Tower*).
   - Millay's *"Renascence"*: **`1912`** (*The Lyric Year*) vs book `1917`.
   - McCrae's *"In Flanders Fields"*: **`1915`** (*Punch*) vs book `1919`.
   - Stevens's *"Sunday Morning"*: **`1915`** (*Poetry*) vs book `1923` (*Harmonium*).
   - Hughes's *"The Negro Speaks of Rivers"*: **`1921`** (*The Crisis*) vs book `1926` (*The Weary Blues*).
   - McKay's *"If We Must Die"*: **`1919`** (*The Liberator*) vs book `1922` (*Harlem Shadows*).
