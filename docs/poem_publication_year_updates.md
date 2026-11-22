# Poem-Level Publication Year Updates in `parsed_poems.parquet`

This document compiles the updates performed on [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet) to add and populate the **`poem_first_publication_year`** column across all 8,955 poem records.

---

## 1. Overview & Motivation

In poetry corpora derived from Project Gutenberg, a collection's publication year often obscures the historical chronology of the individual poems it contains:
- **Periodical Pre-Publications:** Many iconic poems first appeared in magazines, literary journals, or newspapers months or years before their first book collection.
- **Multi-Installment Epics:** Extended works were composed and published in separate installments over decades (e.g., Tennyson's *Idylls of the King* between 1859 and 1885).
- **Composite Books:** Multiple distinct books were later bound together into a single Gutenberg ebook (e.g., Christina Rossetti's *Goblin Market* [1862] and *The Prince's Progress* [1866]).
- **Retrospective & Lifetime Compilations:** Posthumous or career-spanning editions assemble poems written over an author's entire lifetime (e.g., Poe, Shelley, Dunbar, Whittier, Wilde, Hood, Meredith).

To preserve both levels of metadata, [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet) now provides two distinct publication year fields:
- **`first_publication_year`:** The verified earliest publication year of the containing volume / collection.
- **`poem_first_publication_year`:** The verified earliest public print debut of the individual poem.

---

## 2. Quantitative Summary

| Metric | Value |
|---|---|
| **Total Poem Records** | 8,955 |
| **Total Unique Books** | 150 |
| **Concurrent First Publications** (`poem_year == book_year`) | 8,084 poems (90.3%) |
| **Distinct Poem First Publications** (`poem_year != book_year`) | 871 poems (9.7%) |
| **Books Containing Distinct Poem Years** | 28 books |
| **Poem First Publication Year Range** | `1798` to `1929` |
| **Data Integrity** | 100% 4-digit numeric string format, zero null values |

---

## 3. All 28 Books with Poem-Level Variations

The following table summarizes all 28 collections in [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet) where individual poems have distinct earliest publication dates from the containing volume:

| Gutenberg ID | Author | Book Title | Book Year | Varying Poems | Poem Year Range / Values | Primary Reason / Context |
|---|---|---|---|---|---|---|
| `18338` | Paul Laurence Dunbar | *The Complete Poems of Paul Laurence Dunbar* | `1893` | 435 | `1896`, `1899`, `1903`, `1905` | Mapped to original collection installments: *Lyrics of Lowly Life* (1896), *Lyrics of the Hearthside* (1899), *Lyrics of Love and Laughter* (1903), and *Lyrics of Sunshine and Shadow* (1905). |
| `9580` | John Greenleaf Whittier | *Anti-Slavery Poems and Songs of Labor...* | `1837` | 102 | `1832`–`1887` (38 distinct years) | Dated from explicit chronological headnotes and textual dates in the Riverside Edition. |
| `16950` | Christina Rossetti | *Goblin Market, The Prince's Progress...* | `1862` | 76 | `1866` | Poems 0–68 are from *Goblin Market and Other Poems* (1862); poems 69–144 are from *The Prince's Progress and Other Poems* (1866). |
| `9567` | John Greenleaf Whittier | *Narrative and Legendary Poems, Complete* | `1831` | 70 | `1808`–`1886` (38 distinct years) | Dated from explicit headnotes across Whittier's lifetime narratives (e.g. *Snow-Bound* 1866). |
| `4800` | Percy Bysshe Shelley | *The Complete Poetical Works...* | `1810` | 52 | `1812`–`1870` (13 distinct years) | Major works mapped to individual publication years (*Queen Mab* 1813, *Alastor* 1816, *Prometheus* 1820, *Adonais* 1821, *Hellas* 1822, posthumous 1824/1832/1839). |
| `76996` | Edgar Allan Poe | *The Poems of Edgar Allan Poe* | `1827` | 37 | `1829`–`1875` (16 distinct years) | Mapped to individual lifetime magazine and book debuts (*The Raven* 1845, *The Bells* 1849, *Annabel Lee* 1849, *Ulalume* 1847, *Lenore* 1843, *Alone* 1875). |
| `1568` | William Ernest Henley | *Poems* | `1888` | 26 | `1893`, `1898` | *London Voluntaries* section dated to 1893; *Rhymes and Rhythms* section dated to 1898 (*A Book of Verses* baseline is 1888). |
| `15652` | Thomas Hood | *The Poetical Works of Thomas Hood* | `1825` | 11 | `1826`–`1844` (7 distinct years) | Major works dated to first appearances: *The Song of the Shirt* (1843 in *Punch*), *The Bridge of Sighs* (1844), *Eugene Aram* (1829), *Midsummer Fairies* (1827). |
| `1057` | Oscar Wilde | *Poems, with The Ballad of Reading Gaol* | `1881` | 10 | `1878`–`1898` (8 distinct years) | Individual works dated to first printings: *Ravenna* (1878), *The Sphinx* (1894), *The Ballad of Reading Gaol* (1898), periodical poems (1885–1891). |
| `610` | Alfred, Lord Tennyson | *Idylls of the King* | `1859` | 9 | `1862`–`1885` (6 distinct years) | Dated by individual installment publication: *Dedication* (1862), *Holy Grail* group (1869), *Last Tournament* (1871), *Gareth and Lynette* (1872), *Balin and Balan* (1885). |
| `75578` | Eugene Field | *Poems of childhood* | `1889` | 6 | `1892`, `1894` | Mapped to original collection debuts: *With Trumpet and Drum* (1892) and *Love-Songs of Childhood* (1894) (*Western Verse* baseline is 1889). |
| `1459` | T. S. Eliot | *Prufrock and Other Observations* | `1917` | 4 | `1915` | Prior magazine publications: *The Love Song of J. Alfred Prufrock* (*Poetry*, 1915), *Portrait of a Lady* (*Others*, 1915), *Preludes* (*Blast*, 1915), *Rhapsody on a Windy Night* (*Blast*, 1915). |
| `1567` | T. S. Eliot | *Poems* | `1920` | 4 | `1915` | Pre-collected Prufrock-era poems reprinted in the 1920 collection (*Prufrock*, *Portrait of a Lady*, *Preludes*, *Rhapsody* dated to 1915 debuts). |
| `78743` | Wallace Stevens | *Harmonium* | `1923` | 4 | `1915`, `1917`, `1919`, `1922` | Prior magazine publications: *Sunday Morning* (*Poetry*, 1915), *Thirteen Ways of Looking at a Blackbird* (*Others*, 1917), *Anecdote of the Jar* (*Poetry*, 1919), *The Emperor of Ice-Cream* (*The Dial*, 1922). |
| `72985` | W. B. Yeats | *The Tower* | `1928` | 3 | `1924`, `1927` | Prior periodical publications: *Leda and the Swan* (*The Dial*, 1924), *Sailing to Byzantium* (1927). |
| `64989` | Claude McKay | *Harlem Shadows* | `1922` | 3 | `1917`, `1919`, `1921` | Prior magazine publications: *The Harlem Dancer* (*The Seven Arts*, 1917), *If We Must Die* (*The Liberator*, 1919), *America* (*The Liberator*, 1921). |
| `1382` | George Meredith | *Poems, Volume 2* | `1851` | 3 | `1883`, `1887` | Collections assembled in volume: *Poems and Lyrics of the Joy of Earth* (1883), *Ballads and Poems of Tragic Life* (1887). |
| `4399` | Edna St. Vincent Millay | *A Few Figs from Thistles* | `1920` | 2 | `1918`, `1919` | Prior magazine publications: *First Fig* (*Poetry*, 1918), *Recuerdo* (*Poetry*, 1919). |
| `74745` | Langston Hughes | *The Weary Blues* | `1926` | 2 | `1921`, `1925` | Prior magazine publications: *The Negro Speaks of Rivers* (*The Crisis*, 1921), *The Weary Blues* (*Opportunity*, 1925). |
| `29345` | Robert Frost | *Mountain Interval* | `1916` | 2 | `1915` | Prior magazine publications in *The Atlantic Monthly* (August 1915): *The Road Not Taken* and *Birches*. |
| `72987` | W. B. Yeats | *Michael Robartes and the Dancer* | `1921` | 2 | `1916`, `1920` | Prior publications: *Easter, 1916* (privately printed 1916), *The Second Coming* (*The Dial*, November 1920). |
| `70543` | Countee Cullen | *Color* | `1925` | 2 | `1924` | Prior magazine publications: *Incident* (*The Bookman*, 1924), *Yet Do I Marvel* (*The Century Magazine*, 1924). |
| `109` | Edna St. Vincent Millay | *Renascence and Other Poems* | `1917` | 1 | `1912` | Title poem *Renascence* first published in *The Lyric Year* (1912). |
| `1381` | George Meredith | *Poems, Volume 1* | `1851` | 1 | `1862` | Contains *Modern Love* sequence (first published 1862). |
| `25153` | Henry Wadsworth Longfellow | *Tales of a Wayside Inn* | `1863` | 1 | `1860` | *"Paul Revere's Ride"* first published in *The Atlantic Monthly* (January 1861 / issued December 1860). |
| `58611` | Robert Frost | *New Hampshire* | `1923` | 1 | `1920` | *"Fire and Ice"* first published in *Harper's Magazine* (December 1920). |
| `353` | John McCrae | *In Flanders Fields and Other Poems* | `1919` | 1 | `1915` | Title poem *"In Flanders Fields"* first published in *Punch* (December 8, 1915). |
| `56913` | Alfred, Lord Tennyson | *Maud, and Other Poems* | `1855` | 1 | `1854` | *"The Charge of the Light Brigade"* first published in *The Examiner* (December 9, 1854). |

---

## 4. Key Case Studies & Methodologies

### A. Pre-Book Periodical Debuts
Poets in the early 20th century frequently established their reputations through avant-garde and popular magazines (*Poetry: A Magazine of Verse*, *The Dial*, *The Atlantic Monthly*, *The Crisis*, *The Liberator*, *Blast*). Dating these landmark poems to their periodical publication reflects their historical emergence in literary culture:
- **T. S. Eliot:** *"The Love Song of J. Alfred Prufrock"* was submitted by Ezra Pound and published in Harriet Monroe's *Poetry* in **June 1915**, two years before the Egoist Press pamphlet.
- **Robert Frost:** *"The Road Not Taken"* appeared in *The Atlantic Monthly* in **August 1915** before being placed as the opening poem of *Mountain Interval* in late **1916**.
- **John McCrae:** *"In Flanders Fields"* was written during the Second Battle of Ypres and published anonymously in *Punch* on **December 8, 1915**, four years before the posthumous book collection.
- **W. B. Yeats:** *"The Second Coming"* appeared in *The Dial* in **November 1920**, preceding *Michael Robartes and the Dancer* (**1921**).
- **Langston Hughes:** *"The Negro Speaks of Rivers"* was written in 1920 and published in *The Crisis* in **June 1921**, five years before his debut book *The Weary Blues* (**1926**).
- **Claude McKay:** *"If We Must Die"* was published in Max Eastman's *The Liberator* in **July 1919** during the Red Summer, three years before *Harlem Shadows* (**1922**).

### B. Multi-Installment Epics: Tennyson's *Idylls of the King* (`#610`)
Tennyson published the Arthurian cycle across 26 years:
- **1859:** *The Marriage of Geraint*, *Geraint and Enid*, *Merlin and Vivien*, *Lancelot and Elaine*, *Guinevere* (Edward Moxon).
- **1862:** *Dedication* (to Prince Albert).
- **1869:** *The Coming of Arthur*, *The Holy Grail*, *Pelleas and Ettarre*, *The Passing of Arthur* (incorporating the 1842 *Morte d'Arthur*).
- **1871:** *The Last Tournament* (*The Contemporary Review*).
- **1872:** *Gareth and Lynette* (Strahan).
- **1873:** *To the Queen* (Library Edition).
- **1885:** *Balin and Balan* (in *Tiresias and Other Poems*).

In [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet), each idyll now reflects its specific installment date.

### C. Retrospective Editions: Edgar Allan Poe (`#76996`)
Gutenberg ebook `#76996` transcribes a 1900 luxury compilation. In our dataset, each of Poe's 47 poems was mapped to its exact first appearance:
- **1827:** *Tamerlane*, *Spirits of the Dead*, *Evening Star*, *A Dream*, *The Happiest Day*, *The Lake To*, *Song*, *Dreams*, *Stanzas*.
- **1829:** *Al Aaraaf*, *Sonnet—To Science*, *Fairy Land*, *To the River*, *Romance*.
- **1831:** *To Helen* ("Helen, thy beauty..."), *Israfel*, *The City in the Sea*, *The Sleeper*, *The Valley of Unrest*, *A Pæan*.
- **1833–1840:** *The Coliseum* (1833), *To One in Paradise* (1834), *Hymn* (1835), *To F* (1835), *Bridal Ballad* (1837), *To Zante* (1837), *The Haunted Palace* (1839), *Silence* (1840).
- **1843–1848:** *The Conqueror Worm* (1843), *Lenore* (1843), *Dreamland* (1844), *The Raven* (1845), *Eulalie* (1845), *A Valentine* (1846), *Ulalume* (1847), *To M.L.S.* (1847), *An Enigma* (1848), *To Helen* [Whitman] (1848).
- **1849:** *For Annie*, *Annabel Lee*, *The Bells*, *A Dream Within a Dream*, *Eldorado*, *To My Mother*.
- **1875:** *Alone* (written 1829, first published in *Scribner's Monthly*, 1875).

---

## 5. Parquet Schema & Verification Snippet

The resulting table in [parsed_poems.parquet](file:///home/nir/workspace/po/parsed_poems.parquet) has 8 columns:

```python
import pandas as pd

# Load the updated dataset
df = pd.read_parquet('parsed_poems.parquet')

# Verify column presence and data integrity
print("Shape:", df.shape)  # (8955, 8)
print("Columns:", df.columns.tolist())
# ['gutenberg_id', 'title', 'author', 'country', 'first_publication_year', 'poem_title', 'poem_text', 'poem_first_publication_year']

# Compare volume year vs individual poem year
diff = df[df['poem_first_publication_year'] != df['first_publication_year']]
print(f"Total poems with distinct first publication years: {len(diff)}")  # 871
```
