"""Automated Bibliographic Verification and Metadata Enrichment Pipeline.

Audits and standardizes:
1. Author Nationality (Country): author's cultural/national origin (biographical authority).
2. First Book Publication Year: verified historical first edition (correcting reprints and posthumous collections).
3. Individual Poem First Publication Year: earliest public print debut (periodicals, installments, sequences).
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd


class AuthorResolver:
    """Resolves author vital dates and nationality via local authority records and optional Wikidata."""

    # norton_5th_poems: poem count in The Norton Anthology of Poetry, Fifth Edition (Norton/poets_poem_counts.csv)
    # book_count: distinct book count in Core corpus (data/corpus/all_poems.parquet, 166 books)
    LOCAL_AUTHOR_DB: Dict[str, Dict[str, Any]] = {
        "Robert Browning": {"birth": 1812, "death": 1889, "nationality": "England", "sex": "male", "norton_5th_poems": 11, "book_count": 3},
        "Matthew Arnold": {"birth": 1822, "death": 1888, "nationality": "England", "sex": "male", "norton_5th_poems": 5, "book_count": 1},
        "Edgar Allan Poe": {"birth": 1809, "death": 1849, "nationality": "United States", "sex": "male", "norton_5th_poems": 6, "book_count": 1},
        "Percy Bysshe Shelley": {"birth": 1792, "death": 1822, "nationality": "England", "sex": "male", "norton_5th_poems": 12, "book_count": 1},
        "Thomas Hood": {"birth": 1799, "death": 1845, "nationality": "England", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "George Meredith": {"birth": 1828, "death": 1909, "nationality": "England", "sex": "male", "norton_5th_poems": 7, "book_count": 2},
        "Henry Timrod": {"birth": 1828, "death": 1867, "nationality": "United States", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Eugene Field": {"birth": 1850, "death": 1895, "nationality": "United States", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Paul Laurence Dunbar": {"birth": 1872, "death": 1906, "nationality": "United States", "sex": "male", "norton_5th_poems": 4, "book_count": 1},
        "John Greenleaf Whittier": {"birth": 1807, "death": 1892, "nationality": "United States", "sex": "male", "norton_5th_poems": 2, "book_count": 2},
        "Oscar Wilde": {"birth": 1854, "death": 1900, "nationality": "Ireland", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Robert Frost": {"birth": 1874, "death": 1963, "nationality": "United States", "sex": "male", "norton_5th_poems": 20, "book_count": 4},
        "T. S. Eliot": {"birth": 1888, "death": 1965, "nationality": "United States / England", "sex": "male", "norton_5th_poems": 5, "book_count": 3},
        "W. B. Yeats": {"birth": 1865, "death": 1939, "nationality": "Ireland", "sex": "male", "norton_5th_poems": 21, "book_count": 6},
        "Walt Whitman": {"birth": 1819, "death": 1892, "nationality": "United States", "sex": "male", "norton_5th_poems": 18, "book_count": 2},
        "Alfred, Lord Tennyson": {"birth": 1809, "death": 1892, "nationality": "England", "sex": "male", "norton_5th_poems": 29, "book_count": 5},
        "Christina Rossetti": {"birth": 1830, "death": 1894, "nationality": "England", "sex": "female", "norton_5th_poems": 8, "book_count": 2},
        "Bliss Carman": {"birth": 1861, "death": 1929, "nationality": "Canada", "sex": "male", "norton_5th_poems": 0, "book_count": 5},
        "Claude McKay": {"birth": 1889, "death": 1948, "nationality": "Jamaica / United States", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Lola Ridge": {"birth": 1873, "death": 1941, "nationality": "Ireland / United States", "sex": "female", "norton_5th_poems": 0, "book_count": 1},
        "Robert W. Service": {"birth": 1874, "death": 1958, "nationality": "Scotland / Canada", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Bliss Carman & Richard Hovey": {"birth": None, "death": None, "nationality": "Canada / United States", "sex": "male", "norton_5th_poems": 0, "book_count": 2},
        "William Wordsworth": {"birth": 1770, "death": 1850, "nationality": "England", "sex": "male", "norton_5th_poems": 23, "book_count": 2},  # 2 in Core (+1 co-authored in Core; +1 in Corpus B)
        "Samuel Taylor Coleridge": {"birth": 1772, "death": 1834, "nationality": "England", "sex": "male", "norton_5th_poems": 6, "book_count": 0},  # 0 solo in Core (1 co-authored in Core; 1 solo in Corpus B)
        "William Wordsworth & Samuel Taylor Coleridge": {"birth": None, "death": None, "nationality": "England", "sex": "male", "norton_5th_poems": 29, "book_count": 1},  # William Wordsworth: 23 + Samuel Taylor Coleridge: 6
        "Walter Scott": {"birth": 1771, "death": 1832, "nationality": "Scotland", "sex": "male", "norton_5th_poems": 0, "book_count": 2},
        "Lord Byron": {"birth": 1788, "death": 1824, "nationality": "England", "sex": "male", "norton_5th_poems": 9, "book_count": 2},
        "Thomas Moore": {"birth": 1779, "death": 1852, "nationality": "Ireland", "sex": "male", "norton_5th_poems": 0, "book_count": 1},  # 1 in Core (+1 in Corpus B)
        "John Keats": {"birth": 1795, "death": 1821, "nationality": "England", "sex": "male", "norton_5th_poems": 15, "book_count": 3},
        "William Cullen Bryant": {"birth": 1794, "death": 1878, "nationality": "United States", "sex": "male", "norton_5th_poems": 2, "book_count": 1},
        "Felicia Hemans": {"birth": 1793, "death": 1835, "nationality": "England", "sex": "female", "norton_5th_poems": 4, "book_count": 1},
        "Henry Wadsworth Longfellow": {"birth": 1807, "death": 1882, "nationality": "United States", "sex": "male", "norton_5th_poems": 5, "book_count": 1},
        "Emily Dickinson": {"birth": 1830, "death": 1886, "nationality": "United States", "sex": "female", "norton_5th_poems": 41, "book_count": 1},
        "Edward Lear": {"birth": 1812, "death": 1888, "nationality": "England", "sex": "male", "norton_5th_poems": 5, "book_count": 1},
        "William Ernest Henley": {"birth": 1849, "death": 1903, "nationality": "England", "sex": "male", "norton_5th_poems": 0, "book_count": 1},
        "Ezra Pound": {"birth": 1885, "death": 1972, "nationality": "United States", "sex": "male", "norton_5th_poems": 10, "book_count": 4},
        "Wallace Stevens": {"birth": 1879, "death": 1955, "nationality": "United States", "sex": "male", "norton_5th_poems": 13, "book_count": 1},
        "Langston Hughes": {"birth": 1901, "death": 1967, "nationality": "United States", "sex": "male", "norton_5th_poems": 10, "book_count": 1},
        "Countee Cullen": {"birth": 1903, "death": 1946, "nationality": "United States", "sex": "male", "norton_5th_poems": 3, "book_count": 2},
        "Edna St. Vincent Millay": {"birth": 1892, "death": 1950, "nationality": "United States", "sex": "female", "norton_5th_poems": 9, "book_count": 4},
        "John McCrae": {"birth": 1872, "death": 1918, "nationality": "Canada", "sex": "male", "norton_5th_poems": 1, "book_count": 1},
    }

    def __init__(self, use_online_wikidata: bool = False):
        self.use_online = use_online_wikidata
        self.cache: Dict[str, Dict[str, Any]] = dict(self.LOCAL_AUTHOR_DB)

    def resolve(self, author_name: str) -> Dict[str, Any]:
        """Resolves birth, death, nationality, sex, Norton 5th ed. poem count, and Core book count."""
        clean_name = author_name.strip()
        if clean_name in self.cache:
            return self.cache[clean_name]

        if self.use_online:
            online_data = self._query_wikidata(clean_name)
            if online_data:
                self.cache[clean_name] = online_data
                return online_data

        return {
            "birth": None,
            "death": None,
            "nationality": "Unknown",
            "sex": "Unknown",
            "norton_5th_poems": None,
            "book_count": None,
        }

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

    BOOK_CORRECTIONS: Dict[str, str] = {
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
        "5131": "1812",   # Byron: Childe Harold (range 1812–1818 -> 1812 Cantos I-II)
        "21700": "1819",  # Byron: Don Juan (range 1819–1824 -> 1819 Cantos I-II)
        "610": "1859",    # Tennyson: Idylls of the King (range 1859–1885 -> 1859 first 4)
        "16950": "1862",  # Rossetti: Goblin Market / Prince's Progress (range 1862/1866 -> 1862)
    }

    def __init__(self, author_resolver: Optional[AuthorResolver] = None):
        self.author_resolver = author_resolver or AuthorResolver(use_online_wikidata=False)

    def audit_and_correct(self, gutenberg_id: str, author: str, raw_year: str) -> Tuple[str, str]:
        """Returns (corrected_year, audit_flag)."""
        gid = str(gutenberg_id).strip()
        if gid in self.BOOK_CORRECTIONS:
            return self.BOOK_CORRECTIONS[gid], "CORRECTED_FROM_REPRINT_OR_RANGE"

        # Check for posthumous anomaly
        auth_info = self.author_resolver.resolve(author)
        death = auth_info.get("death")
        if death and raw_year and str(raw_year).isdigit():
            if int(raw_year) > death + 1:
                return str(raw_year), "ANOMALY_POSTHUMOUS_DATE_DETECTED"

        # If it's a multi-year range string like "1812–1818" not explicitly in table
        m = re.match(r"^(1[789]\d{2}|19[0-2]\d)\b", str(raw_year or ""))
        if m and not str(raw_year).isdigit():
            return m.group(1), "CLEANED_RANGE_STRING"

        return str(raw_year or "").strip(), "VERIFIED_FIRST_EDITION"


class PoemYearExtractor:
    """Determines individual poem publication dates via authoritative bibliographies and text parsing."""

    TERMINAL_DATE_REGEX = re.compile(
        r'^\s*\[?(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*)?(1[789]\d{2}|19[0-2]\d)\]?\.?\s*$',
        re.IGNORECASE
    )

    TENNYSON_IDYLLS: Dict[str, str] = {
        'Dedication': '1862', 'The Coming of Arthur': '1869', 'Gareth and Lynette': '1872',
        'The Marriage of Geraint': '1859', 'Geraint and Enid': '1859', 'Balin and Balan': '1885',
        'Merlin and Vivien': '1859', 'Lancelot and Elaine': '1859', 'The Holy Grail': '1869',
        'Pelleas and Ettarre': '1869', 'The Last Tournament': '1871', 'Guinevere': '1859',
        'The Passing of Arthur': '1869', 'To the Queen': '1873'
    }

    BOOK_4800_DATES: Dict[str, str] = {
        'The Daemon of the World': '1816', 'Alastor: Or, the Spirit of Solitude': '1816',
        'The Revolt of Islam': '1818', 'Prince Athanase — Published Part1': '1824',
        'Rosalind and Helen': '1819', 'Julian and Maddalo': '1824',
        'Prometheus Unbound': '1820', 'The Cenci': '1819', 'The Mask of Anarchy': '1832',
        'Peter Bell the Third': '1839', 'Letter to Maria Gisborne': '1824',
        'The Witch of Atlas': '1824', 'Oedipus Tyrannus': '1820', 'Epipsychidion': '1821',
        'Adonais': '1821', 'Hellas': '1822', 'Charles the First': '1824',
        'The Triumph of Life': '1824', 'STANZAS.—APRIL, 1814': '1816', 'MUTABILITY': '1816',
        'A SUMMER EVENING CHURCHYARD': '1816', 'TO WORDSWORTH': '1816',
        'FEELINGS OF A REPUBLICAN ON THE FALL OF BONAPARTE': '1816', 'THE SUNSET': '1824',
        'HYMN TO INTELLECTUAL BEAUTY': '1817', 'MONT BLANC': '1817', 'OZYMANDIAS': '1818',
        'LINES WRITTEN AMONG THE EUGANEAN HILLS': '1819',
        'STANZAS WRITTEN IN DEJECTION, NEAR NAPLES': '1824', 'SONG TO THE MEN OF ENGLAND': '1839',
        'ODE TO HEAVEN': '1820', 'ODE TO THE WEST WIND': '1820', 'AN EXHORTATION': '1820',
        'THE INDIAN SERENADE': '1822', 'The Sensitive Plant': '1820', 'A VISION OF THE SEA': '1820',
        'THE CLOUD': '1820', 'TO A SKYLARK': '1820', 'ODE TO LIBERTY': '1820',
        'ARETHUSA': '1824', 'HYMN OF APOLLO': '1824', 'HYMN OF PAN': '1824',
        'THE QUESTION': '1822', 'ODE TO NAPLES': '1824', 'TIME LONG PAST': '1870',
        'TO NIGHT': '1824', 'TO JANE: THE INVITATION': '1824', 'TO JANE: THE RECOLLECTION': '1824',
        'WITH A GUITAR, TO JANE': '1832', 'Queen Mab': '1813', 'THE DEVIL’S WALK': '1812'
    }

    BOOK_15652_DATES: Dict[str, str] = {
        'ODE ON A DISTANT PROSPECT OF CLAPHAM ACADEMY': '1826',
        'THE PLEA OF THE MIDSUMMER FAIRIES': '1827', 'HERO AND LEANDER': '1827',
        'THE DREAM OF EUGENE ARAM': '1829', 'ODE TO RAE WILSON, ESQ': '1837',
        'MISS KILMANSEGG AND HER PRECIOUS LEG': '1840', 'THE SONG OF THE SHIRT': '1843',
        'THE HAUNTED HOUSE': '1844', 'THE BRIDGE OF SIGHS': '1844',
        'FAITHLESS SALLY BROWN': '1826', 'FAITHLESS NELLY GRAY': '1826'
    }

    BOOK_1057_DATES: Dict[str, str] = {
        'Symphony In Yellow': '1889', 'In The Forest': '1889', 'To My Wife': '1888',
        'With A Copy Of ‘A House Of Pomegranates’': '1891', 'Roses And Rue': '1885',
        'Désespoir': '1888', 'Pan': '1880', 'The Sphinx': '1894',
        'The Ballad Of Reading Gaol': '1898', 'Ravenna': '1878'
    }

    BOOK_1568_DATES: Dict[str, str] = {
        'London Voluntaries': '1893',
        'Rhymes And Rhythms I — WHERE forlorn sunsets flare and fade': '1898',
        'Rhymes And Rhythms II — WE are the Choice of the Will: God, when He gave the word': '1898',
        'Rhymes And Rhythms III — A DESOLATE shore,': '1898',
        'Rhymes And Rhythms IV — IT came with the threat of a waning moon': '1898',
        'Rhymes And Rhythms V — WHY, my heart, do we love her so?': '1898',
        'Rhymes And Rhythms VI — ONE with the ruined sunset,': '1898',
        'Rhymes And Rhythms VII — THERE’S a regret': '1898',
        'Rhymes And Rhythms VIII — TIME and the Earth—': '1898',
        'Rhymes And Rhythms IX — ‘AS like the Woman as you can’—': '1898',
        'Rhymes And Rhythms X — MIDSUMMER midnight skies,': '1898',
        'Rhymes And Rhythms XI — GULLS in an aëry morrice': '1898',
        'Rhymes And Rhythms XII — SOME starlit garden grey with dew,': '1898',
        'Rhymes And Rhythms XIII — UNDER a stagnant sky,': '1898',
        'Rhymes And Rhythms XIV — FRESH from his fastnesses': '1898',
        'Rhymes And Rhythms XV — YOU played and sang a snatch of song,': '1898',
        'Rhymes And Rhythms XVI — SPACE and dread and the dark—': '1898',
        'Rhymes And Rhythms XVII — TREE, Old Tree of the Triple Crook': '1898',
        'Rhymes And Rhythms XVIII — WHEN you wake in your crib,': '1898',
        'Rhymes And Rhythms XIX — O, TIME and Change, they range and range': '1898',
        'Rhymes And Rhythms XX — THE shadow of Dawn;': '1898',
        'Rhymes And Rhythms XXI — WHEN the wind storms by with a shout, and the stern sea-caves': '1898',
        'Rhymes And Rhythms XXII — TREES and the menace of night;': '1898',
        'Rhymes And Rhythms XXIII — HERE they trysted, here they strayed,': '1898',
        'Rhymes And Rhythms XXIV — NOT to the staring Day,': '1898',
        'Rhymes And Rhythms XXV — WHAT have I done for you,': '1898'
    }

    BOOK_75578_DATES: Dict[str, str] = {
        'The Sugar-Plum Tree': '1892', 'The Dinkey-Bird': '1894', 'The Duel': '1894',
        'The Fly-Away Horse': '1894', 'Little Miss Brag': '1894', 'The Shut-Eye Train': '1894'
    }

    BOOK_76996_DATES: Dict[str, str] = {
        'The Raven': '1845', 'The Bells': '1849', 'Ulalume': '1847', 'Bridal Ballad': '1837',
        'Lenore': '1843', 'A Valentine': '1846', 'An Enigma': '1848', 'Annabel Lee': '1849',
        'For Annie': '1849', 'To F—S S. O—D': '1835', 'The City In The Sea': '1831',
        'The Conqueror Worm': '1843', 'The Sleeper': '1831', 'The Coliseum': '1833',
        'Dreamland': '1844', 'Eulalie': '1845', 'To My Mother': '1849', 'Eldorado': '1849',
        'To F': '1835', 'To One In Paradise': '1834', 'Hymn': '1835',
        'A Dream Within A Dream': '1849', 'To Zante': '1837', 'The Haunted Palace': '1839',
        'Silence': '1840', 'Israfel': '1831', 'To M. L. S': '1847', 'The Valley Of Unrest': '1831',
        'Sonnet—To Science': '1829', 'Fairy Land': '1829', 'A Pæan': '1831', 'Alone': '1875',
        'To The River': '1829', 'Romance': '1829', 'Al Aaraaf. Part I': '1829'
    }

    BOOK_1381_DATES: Dict[str, str] = {'Modern Love': '1862'}
    BOOK_1382_DATES: Dict[str, str] = {
        'The Woods of Westermain': '1883', 'The Lark Ascending': '1883',
        'The Nuptials Of Attila': '1887'
    }

    PERIODICAL_LANDMARKS: List[Tuple[str, str, str]] = [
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
        ("Anecdote of the Jar", "Stevens", "1919"),
        ("The Negro Speaks of Rivers", "Hughes", "1921"),
        ("The Weary Blues", "Hughes", "1925"),
        ("Incident", "Cullen", "1924"),
        ("Yet Do I Marvel", "Cullen", "1924"),
        ("If We Must Die", "McKay", "1919"),
        ("The Harlem Dancer", "McKay", "1917"),
        ("America", "McKay", "1921"),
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
        b_yr = str(book_year).strip()

        # 1. Tennyson's Idylls
        if gid == "610" and title_clean in self.TENNYSON_IDYLLS:
            return self.TENNYSON_IDYLLS[title_clean]

        # 2. Christina Rossetti (Goblin Market vs Prince's Progress)
        if gid == "16950":
            return "1862" if book_poem_index < 69 else "1866"

        # 3. Edgar Allan Poe
        if gid == "76996":
            if title_clean == "To Helen":
                # First "To Helen" (row index < 15) is 1848, second in earlier poems section is 1831
                return "1848" if book_poem_index < 15 else "1831"
            elif title_clean in self.BOOK_76996_DATES:
                return self.BOOK_76996_DATES[title_clean]
            return b_yr

        # 4. Paul Laurence Dunbar (underlying volumes)
        if gid == "18338":
            if book_poem_index < 126:
                return "1896"
            elif book_poem_index < 241:
                return "1899"
            elif book_poem_index < 350:
                return "1903"
            return "1905"

        # 5. Percy Bysshe Shelley
        if gid == "4800" and title_clean in self.BOOK_4800_DATES:
            return self.BOOK_4800_DATES[title_clean]

        # 6. Thomas Hood
        if gid == "15652" and title_clean in self.BOOK_15652_DATES:
            return self.BOOK_15652_DATES[title_clean]

        # 7. William Ernest Henley
        if gid == "1568" and title_clean in self.BOOK_1568_DATES:
            return self.BOOK_1568_DATES[title_clean]

        # 8. Oscar Wilde
        if gid == "1057" and title_clean in self.BOOK_1057_DATES:
            return self.BOOK_1057_DATES[title_clean]

        # 9. Eugene Field
        if gid == "75578" and title_clean in self.BOOK_75578_DATES:
            return self.BOOK_75578_DATES[title_clean]

        # 10. George Meredith
        if gid == "1381" and title_clean in self.BOOK_1381_DATES:
            return self.BOOK_1381_DATES[title_clean]
        elif gid == "1382" and title_clean in self.BOOK_1382_DATES:
            return self.BOOK_1382_DATES[title_clean]

        # 11. Check in-text terminal date markers (Whittier Riverside editions)
        if gid in ["9580", "9567"] and poem_text:
            lines = [l.strip() for l in poem_text.strip().split("\n") if l.strip()]
            for l in reversed(lines[-4:]):
                m = self.TERMINAL_DATE_REGEX.match(l)
                if m:
                    return m.group(1)
            return b_yr

        # 12. Check landmark periodical pre-publications (ensure not a TOC block)
        if len(title_clean) < 80:
            for landmark_title, author_sub, pub_year in self.PERIODICAL_LANDMARKS:
                if author_sub.lower() in author.lower() and landmark_title.lower() in title_clean.lower():
                    return pub_year

        # Default fallback: book publication year
        return b_yr


class PoetryVerificationPipeline:
    """Orchestrates end-to-end dataset verification and enrichment."""

    def __init__(self, use_online_wikidata: bool = False):
        self.author_resolver = AuthorResolver(use_online_wikidata)
        self.book_auditor = BookYearAuditor(self.author_resolver)
        self.poem_extractor = PoemYearExtractor()

    def process_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Processes the input DataFrame and returns verified 8-column DataFrame."""
        enriched = df.copy()

        # Step 1: Verify & standardize Country (Nationality)
        for author in enriched["author"].unique():
            auth_data = self.author_resolver.resolve(author)
            mask = enriched["author"] == author
            if auth_data.get("nationality") and auth_data["nationality"] != "Unknown":
                enriched.loc[mask, "country"] = auth_data["nationality"]

        # Step 2: Verify & standardize First Book Publication Year
        for gid in enriched["gutenberg_id"].unique():
            mask = enriched["gutenberg_id"] == gid
            first_row = enriched[mask].iloc[0]
            corrected_year, _ = self.book_auditor.audit_and_correct(
                gid, first_row["author"], first_row["first_publication_year"]
            )
            enriched.loc[mask, "first_publication_year"] = corrected_year

        # Step 3: Compute First Poem Publication Year
        poem_years: List[str] = []
        for gid, group in enriched.groupby("gutenberg_id", sort=False):
            for idx, (_, row) in enumerate(group.iterrows()):
                p_yr = self.poem_extractor.extract_poem_year(
                    gutenberg_id=row["gutenberg_id"],
                    author=row["author"],
                    poem_title=row["poem_title"],
                    poem_text=row["poem_text"] if "poem_text" in row and pd.notna(row["poem_text"]) else "",
                    book_year=row["first_publication_year"],
                    book_poem_index=idx
                )
                poem_years.append(p_yr)

        enriched["poem_first_publication_year"] = poem_years

        # Validation assertions
        assert enriched["poem_first_publication_year"].notnull().all(), "Null poem years found!"
        assert all(len(y) == 4 and y.isdigit() for y in enriched["poem_first_publication_year"]), "Invalid poem year formats!"
        assert all(len(y) == 4 and y.isdigit() for y in enriched["first_publication_year"]), "Invalid book year formats!"

        return enriched


if __name__ == "__main__":
    import sys
    from pathlib import Path

    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/corpus/parsed_poems.parquet")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else in_path

    print(f"Reading input: {in_path}")
    raw_df = pd.read_parquet(in_path)
    pipeline = PoetryVerificationPipeline(use_online_wikidata=False)
    verified_df = pipeline.process_dataframe(raw_df)
    print(f"Writing verified output: {out_path} ({len(verified_df)} records)")
    verified_df.to_parquet(out_path, index=False)
    print("Done!")
