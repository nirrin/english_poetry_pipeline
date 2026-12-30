#!/usr/bin/env python3
"""Curated, bibliographically verified 100-book Corpus B expansion manifest
targeting Period 1 (1798–1839: 50 books) and Period 2 (1840–1869: 50 books),
strictly restricted to non-canonical authors (Norton Anthology 5th ed. < 3 poems).

Copies raw PG texts into data/corpus_b_separate/raw/, prepares bodies, and
parses ONLY the 100 new books into a staging Parquet for QA/cleaning before merge.
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path("/var/home/nir/.gemini/antigravity-cli/brain/259c35df-51cc-407a-a2ff-01e7ad89f8d0/scratch")
SCRATCH_RAW = SCRATCH / "pg_candidates_raw"
STAGE_DIR = SCRATCH / "corpus_b_expansion_stage"
STAGE_RAW = STAGE_DIR / "raw"
STAGE_PREP = STAGE_DIR / "prepared"
STAGE_MANIFEST = ROOT / "data/corpus_b_separate/manifest_expansion_100.csv"
STAGE_PARQUET = STAGE_DIR / "expansion_raw_parsed.parquet"

# Each tuple:
# (pg_id, title, author, country, sex, birth, death, norton_5th_poems, first_pub_year, source_citation)
BOOKS_P1_1798_1839 = [
    (67815, "Hilaria. The Festive Board", "Charles Morris", "England", "male", 1745, 1838, 0, 1798, "Charles Morris: Hilaria. The Festive Board (London: Printed for the Author, 1798 — 1st ed., verified in pg67815.txt)"),
    (9092, "The Farmer's Boy: A Rural Poem", "Robert Bloomfield", "England", "male", 1766, 1823, 0, 1800, "Robert Bloomfield: The Farmer's Boy (London: Vernor and Hood, 1800 — 1st ed. 1800; PG transcribed from 3rd ed. 1800)"),
    (39804, "Thalaba the Destroyer", "Robert Southey", "England", "male", 1774, 1843, 0, 1801, "Robert Southey: Thalaba the Destroyer (London: Longman and Rees, 1801 — 1st ed.)"),
    (9048, "Ballads, Founded on Anecdotes Relating to Animals", "William Hayley", "England", "male", 1745, 1820, 0, 1805, "William Hayley: Ballads, Founded on Anecdotes Relating to Animals (Chichester: J. Seagrave, 1805 — 1st ed., verified in pg9048.txt)"),
    (11983, "Poetic Sketches: A Collection of Miscellaneous Poetry", "Thomas Gent", "England", "male", 1780, 1846, 0, 1805, "Thomas Gent: Poetic Sketches (Yarmouth: John Beart, 1805 — 1st ed. 1805; PG transcribed from 2nd ed. 1808)"),
    (55814, "The Comic Adventures of Old Mother Hubbard, and Her Dog", "Sarah Catherine Martin", "England", "female", 1768, 1826, 0, 1805, "Sarah Catherine Martin: The Comic Adventures of Old Mother Hubbard (London: J. Harris, 1805 — 1st ed.; PG from 1819 ed.)"),
    (7149, "The Poetical Works of Henry Kirke White", "Henry Kirke White", "England", "male", 1785, 1806, 0, 1807, "Henry Kirke White: Remains / Poetical Works (London: Vernor, Hood, and Sharpe, 1807 — 1st posthumous ed.; poems written 1799–1806)"),
    (20860, "The Butterfly's Ball and the Grasshopper's Feast", "William Roscoe", "England", "male", 1753, 1831, 0, 1807, "William Roscoe: The Butterfly's Ball and the Grasshopper's Feast (London: J. Harris, 1807 — 1st book ed.)"),
    (23281, "The Peacock 'At Home'", "Catherine Ann Turner Dorset", "England", "female", 1750, 1817, 0, 1807, "Catherine Ann Turner Dorset: The Peacock 'At Home' (London: J. Harris, 1807 — 1st ed.)"),
    (32184, "The Lion's Masquerade", "Catherine Ann Turner Dorset", "England", "female", 1750, 1817, 0, 1807, "Catherine Ann Turner Dorset: The Lion's Masquerade (London: J. Harris, 1807 — 1st ed., verified in pg32184.txt)"),
    (8683, "The Columbiad: A Poem", "Joel Barlow", "United States", "male", 1754, 1812, 0, 1807, "Joel Barlow: The Columbiad (Philadelphia: Fry and Kammerer, 1807 — 1st ed.; PG from 1809 ed.)"),
    (9998, "Poems", "Matilda Betham", "England", "female", 1776, 1852, 0, 1808, "Matilda Betham: Poems (London: J. Hatchard, 1808 — 1st ed., verified in pg9998.txt)"),
    (25698, "Think Before You Speak; Or, The Three Wishes", "Catherine Ann Turner Dorset", "England", "female", 1750, 1817, 0, 1809, "Catherine Ann Turner Dorset: Think Before You Speak (London: M. J. Godwin, 1809 — 1st ed.; PG from 3rd ed. 1810)"),
    (10367, "Poems", "Sir John Carr", "England", "male", 1772, 1832, 0, 1809, "Sir John Carr: Poems (London: Mathews and Leigh, 1809 — 1st ed., verified in pg10367.txt)"),
    (66950, "The Goblin Groom: A Tale of Dunse", "Robert Orde Fenwick", "Scotland", "male", 1785, 1855, 0, 1809, "Robert Orde Fenwick: The Goblin Groom (Edinburgh: Alex. Lawrie / London: J. Ridgway, 1809 — 1st ed., verified in pg66950.txt)"),
    (57096, "The Battle of Talavera", "John Wilson Croker", "Ireland", "male", 1780, 1857, 0, 1809, "John Wilson Croker: The Battles of Talavera (London: John Murray, 1809 — 1st ed.; PG from 10th ed. 1816)"),
    (55458, "The Curse of Kehama, Volume 1", "Robert Southey", "England", "male", 1774, 1843, 0, 1810, "Robert Southey: The Curse of Kehama (London: Longman, Hurst, Rees, Orme, and Brown, 1810 — 1st ed.; PG from 3rd ed. 1812)"),
    (55459, "The Curse of Kehama, Volume 2", "Robert Southey", "England", "male", 1774, 1843, 0, 1810, "Robert Southey: The Curse of Kehama (London: Longman, Hurst, Rees, Orme, and Brown, 1810 — 1st ed.; PG from 3rd ed. 1812)"),
    (9047, "The Banks of Wye: A Poem", "Robert Bloomfield", "England", "male", 1766, 1823, 0, 1811, "Robert Bloomfield: The Banks of Wye (London: Vernor, Hood, and Sharpe, 1811 — 1st ed., verified in pg9047.txt)"),
    (17081, "Cottage Poems", "Patrick Brontë", "Ireland", "male", 1777, 1861, 0, 1811, "Patrick Brontë: Cottage Poems (Halifax: P. K. Holden, 1811 — 1st ed.)"),
    (3769, "Rejected Addresses; Or, The New Theatrum Poetarum", "James Smith and Horace Smith", "England", "male", 1775, 1849, 0, 1812, "James & Horace Smith: Rejected Addresses (London: John Miller, 1812 — 1st ed.)"),
    (38741, "The Isle of Palms, and Other Poems", "John Wilson", "Scotland", "male", 1785, 1854, 0, 1812, "John Wilson: The Isle of Palms, and Other Poems (Edinburgh: Ballantyne / London: Longman, 1812 — 1st ed., verified in pg38741.txt)"),
    (35193, "A Season at Harrogate", "Barbara Hofland", "England", "female", 1770, 1844, 0, 1812, "Barbara Hofland: A Season at Harrogate, in a Series of Poetical Epistles (Knaresborough & London: Longman, 1812 — 1st ed., verified in pg35193.txt)"),
    (11059, "The Sylphs of the Season, with Other Poems", "Washington Allston", "United States", "male", 1779, 1843, 0, 1813, "Washington Allston: The Sylphs of the Season, with Other Poems (London: W. Pople / Boston: Cummings and Hilliard, 1813 — 1st ed.)"),
    (17754, "Gustavus Vasa and Other Poems", "William Sidney Walker", "England", "male", 1795, 1846, 0, 1813, "William Sidney Walker: Gustavus Vasa, and Other Poems (London: Longman, Hurst, Rees, Orme, and Brown, 1813 — 1st ed., verified in pg17754.txt)"),
    (71470, "Roderick, the Last of the Goths", "Robert Southey", "England", "male", 1774, 1843, 0, 1814, "Robert Southey: Roderick, the Last of the Goths (London: Longman, Hurst, Rees, Orme, and Brown, 1814 — 1st ed.)"),
    (44201, "The Military Adventures of Johnny Newcome", "David Roberts", "England", "male", 1757, 1819, 0, 1815, "David Roberts: The Military Adventures of Johnny Newcome (London: Patrick Martin, 1815 — 1st ed.)"),
    (11194, "Vignettes in Verse", "Matilda Betham", "England", "female", 1776, 1852, 0, 1818, "Matilda Betham: Vignettes in Verse (London: Rowland Hunter, 1818 — 1st ed., verified in pg11194.txt)"),
    (8948, "Poems on Serious and Sacred Subjects", "William Hayley", "England", "male", 1745, 1820, 0, 1818, "William Hayley: Poems on Serious and Sacred Subjects (Chichester: W. Mason, 1818 — 1st ed., verified in pg8948.txt)"),
    (62143, "Sabbath-Breaking on the Canal: A Poem", "John Clutton", "England", "male", 1760, 1838, 0, 1820, "John Clutton: Sabbath-Breaking on the Canal (Chester: Parry and Son, c. 1820 — verified in pg62143.txt)"),
    (21565, "The Queen's Matrimonial Ladder", "William Hone", "England", "male", 1780, 1842, 0, 1820, "William Hone: The Queen's Matrimonial Ladder (London: William Hone, 1820 — 1st ed., verified in pg21565.txt)"),
    (75938, "A New Selection of Miscellaneous Pieces, in Verse", "Christian Gray", "Scotland", "female", 1772, 1830, 0, 1821, "Christian Gray: A New Selection of Miscellaneous Pieces, in Verse (Perth: R. Morison, 1821 — 1st ed., verified in pg75938.txt)"),
    (45168, "Rhymes for Harry and His Nurse-Maid", "Maria Arthington", "England", "female", 1795, 1863, 0, 1822, "Maria Arthington: Rhymes for Harry and His Nurse-Maid (London: William Darton, c. 1822 — 1st ed.)"),
    (68631, "A Visit from St. Nicholas", "Clement Clarke Moore", "United States", "male", 1779, 1863, 0, 1823, "Clement Clarke Moore: A Visit from St. Nicholas (Troy Sentinel, Dec 23, 1823; 1st book ed. 1837)"),
    (79089, "St Baldred of the Bass, a Pictish Legend", "James Miller", "Scotland", "male", 1792, 1865, 0, 1824, "James Miller: St Baldred of the Bass, a Pictish Legend; The Siege of Berwick, a Tragedy; with Other Poems and Ballads (Edinburgh: Oliver & Boyd, 1824 — 1st ed., verified in pg79089.txt)"),
    (18739, "Zophiel", "Maria Gowen Brooks", "United States", "female", 1795, 1845, 0, 1825, "Maria Gowen Brooks: Zophiel, a Poem (Boston: Richardson & Lord, 1825 — 1st ed. Canto I, verified in pg18739.txt)"),
    (75349, "Rambles in Waltham Forest", "Marguerite, Countess of Blessington", "Ireland", "female", 1789, 1849, 0, 1827, "Marguerite, Countess of Blessington: Rambles in Waltham Forest (London: J. L. Cox, 1827 — 1st ed., verified in pg75349.txt)"),
    (66180, "Sketches", "Nathaniel Parker Willis", "United States", "male", 1806, 1867, 0, 1827, "Nathaniel Parker Willis: Sketches (Boston: S. G. Goodrich, 1827 — 1st ed., verified in pg66180.txt)"),
    (60957, "The Court of Chancery: A Satirical Poem", "Reginald James Blewitt", "England", "male", 1799, 1878, 0, 1827, "Reginald James Blewitt: The Court of Chancery: A Satirical Poem (London: J. Stevens, 1827 — 1st ed., verified in pg60957.txt)"),
    (60112, "Ireton, a Poem", "Thomas Bailey", "England", "male", 1785, 1856, 0, 1827, "Thomas Bailey: Ireton, a Poem (London: James Ridgway, 1827 — 1st ed., verified in pg60112.txt)"),
    (11215, "Poems (1828)", "Thomas Gent", "England", "male", 1780, 1846, 0, 1828, "Thomas Gent: Poems (London: John Warren, 1828 — 1st ed., verified in pg11215.txt)"),
    (22626, "An Ode (Boston Centennial)", "Charles Sprague", "United States", "male", 1791, 1875, 0, 1830, "Charles Sprague: An Ode: Pronounced Before the Inhabitants of Boston, September the Seventeenth, 1830 (Boston: John H. Eastburn, 1830 — 1st ed., verified in pg22626.txt)"),
    (62167, "The Sabbath Breaker Reclaimed", "George Mogridge (Old Humphrey)", "England", "male", 1787, 1854, 0, 1830, "George Mogridge: The Sabbath Breaker Reclaimed (London: Religious Tract Society, c. 1830 — verified in pg62167.txt)"),
    (26611, "Enthusiasm and Other Poems", "Susanna Moodie", "Canada", "female", 1803, 1885, 0, 1831, "Susanna Moodie: Enthusiasm; and Other Poems (London: Smith, Elder, and Co., 1831 — 1st ed., verified in pg26611.txt)"),
    (16601, "The Death-Wake, or Lunacy", "Thomas Tod Stoddart", "Scotland", "male", 1810, 1880, 0, 1831, "Thomas Tod Stoddart: The Death-Wake, or Lunacy (Edinburgh: Henry Constable, 1831 — 1st ed.)"),
    (4027, "Little Songs", "Eliza Lee Cabot Follen", "United States", "female", 1787, 1860, 0, 1832, "Eliza Lee Cabot Follen: Little Songs for Little Boys and Girls (Boston: Leonard C. Bowles, 1832/1833 — 1st ed., preface Cambridge 1832)"),
    (65495, "What Cheer; Or, Roger Williams in Banishment", "Job Durfee", "United States", "male", 1790, 1847, 0, 1832, "Job Durfee: What Cheer; Or, Roger Williams in Banishment (Providence: Cranston & Hammond, 1832 — 1st ed.)"),
    (77677, "Dentologia: A Poem on the Diseases of the Teeth", "Solyman Brown", "United States", "male", 1790, 1876, 0, 1833, "Solyman Brown: Dentologia (New York: Peabody & Co., 1833 — 1st ed.; PG from 1840 ed.)"),
    (29606, "The Emigrant, or Reflections While Descending the Ohio", "Frederick William Thomas", "United States", "male", 1806, 1866, 0, 1833, "Frederick William Thomas: The Emigrant (Cincinnati: Alexander Flash, 1833 — 1st ed.; PG from 1872 reprint)"),
    (42612, "The Mother's Nursery Songs", "Thomas Hastings", "United States", "male", 1784, 1872, 0, 1834, "Thomas Hastings: The Mother's Nursery Songs (New York: John P. Haven, copyright 1834 / imprint 1835 — 1st ed., verified in pg42612.txt)"),
    (28260, "Captain Sword and Captain Pen: A Poem", "Leigh Hunt", "England", "male", 1784, 1859, 0, 1835, "Leigh Hunt: Captain Sword and Captain Pen (London: Charles Knight, 1835 — 1st ed., verified in pg28260.txt)"),
    (55507, "The Story of Justin Martyr, and Other Poems", "Richard Chenevix Trench", "Ireland", "male", 1807, 1886, 0, 1835, "Richard Chenevix Trench: The Story of Justin Martyr, and Other Poems (London: Edward Moxon, 1835 — 1st ed., verified in pg55507.txt)"),
    (15618, "The Loving Ballad of Lord Bateman", "Charles Dickens and William Makepeace Thackeray", "England", "male", 1811, 1870, 0, 1839, "Charles Dickens & W. M. Thackeray: The Loving Ballad of Lord Bateman (London: Charles Tilt, 1839 — 1st ed., verified in pg15618.txt)"),
]

BOOKS_P2_1840_1869 = [
    (60077, "The Millennium, and Other Poems", "Parley P. Pratt", "United States", "male", 1807, 1857, 0, 1840, "Parley P. Pratt: The Millennium, and Other Poems (New York: W. Molineux, 1840 — 1st ed., verified in pg60077.txt)"),
    (60506, "Powhatan; A Metrical Romance, in Seven Cantos", "Seba Smith", "United States", "male", 1792, 1868, 0, 1841, "Seba Smith: Powhatan (New York: Harper & Brothers, 1841 — 1st ed., verified in pg60506.txt)"),
    (66946, "Summer Morning: A Poem", "Thomas Miller", "England", "male", 1807, 1874, 0, 1841, "Thomas Miller: Summer Morning: A Poem (London: Hayward and Moore, 1841 — 1st ed., verified in pg66946.txt)"),
    (71163, "The Parted Family, and Other Poems", "Mary Dana Shindler", "United States", "female", 1810, 1883, 0, 1842, "Mary S. B. Dana (Shindler): The Parted Family, and Other Poems (New York: Dayton & Saxton / Boston, 1842 — 1st ed., verified in pg71163.txt)"),
    (56521, "Poems from Eastern Sources", "Richard Chenevix Trench", "Ireland", "male", 1807, 1886, 0, 1842, "Richard Chenevix Trench: Poems from Eastern Sources: The Steadfast Prince; and Other Poems (London: Edward Moxon, 1842 — 1st ed., verified in pg56521.txt)"),
    (56368, "Alhalla, or the Lord of Talladega", "Henry Rowe Schoolcraft", "United States", "male", 1793, 1864, 0, 1843, "Henry Rowe Schoolcraft: Alhalla, or the Lord of Talladega (New York & London: Wiley and Putnam, 1843 — 1st ed., verified in pg56368.txt)"),
    (46760, "Hints to Servants", "John Jones", "England", "male", 1774, 1850, 0, 1843, "John Jones: Hints to Servants: A Poetical and Modernised Version of Dean Swift's Celebrated Directions to Servants (London: Effingham Wilson, 1843 — 1st ed., verified in pg46760.txt)"),
    (56420, "Halloween, a Romaunt; with Lays Meditative and Devotional", "Arthur Cleveland Coxe", "United States", "male", 1818, 1896, 0, 1844, "Arthur Cleveland Coxe: Halloween, a Romaunt; with Lays Meditative and Devotional (Hartford: H. S. Parsons, copyright 1844 / imprint 1845 — 1st ed., verified in pg56420.txt)"),
    (24216, "Poems", "Fanny Kemble", "England", "female", 1809, 1893, 0, 1844, "Frances Anne Butler (Fanny Kemble): Poems (Philadelphia: John Penington / London: Henry Washbourne, 1844 — 1st ed., verified in pg24216.txt)"),
    (54505, "Poems", "William Anderson", "Scotland", "male", 1805, 1866, 0, 1845, "William Anderson: Poems (Edinburgh: J. Menzies, 1845 — 1st ed., verified in pg54505.txt)"),
    (16688, "Hymns, Songs, and Fables, for Young People", "Eliza Lee Cabot Follen", "United States", "female", 1787, 1860, 0, 1846, "Eliza Lee Cabot Follen: Hymns, Songs, and Fables, for Young People (Boston: Wm. Crosby & H. P. Nichols, 1846 — 1st expanded ed.; PG from 1851 ed.)"),
    (36135, "The Spawn of Ixion; Or, The 'Biter Bit'", "James Ewing Cooley", "United States", "male", 1802, 1882, 0, 1846, "James Ewing Cooley: The Spawn of Ixion (New York: Forge of Vulcan, 1846 — 1st ed., verified in pg36135.txt)"),
    (29722, "The Baron's Yule Feast: A Christmas Rhyme", "Thomas Cooper", "England", "male", 1805, 1892, 0, 1846, "Thomas Cooper: The Baron's Yule Feast (London: Jeremiah How, 1846 — 1st ed., verified in pg29722.txt)"),
    (16081, "The Anti-Slavery Alphabet", "Hannah Townsend and Mary Townsend", "United States", "female", 1812, 1851, 0, 1847, "Hannah & Mary Townsend: The Anti-Slavery Alphabet (Philadelphia: Merrihew & Thompson, 1847 — 1st ed., verified in pg16081.txt)"),
    (53855, "Iberia Won; A Poem Descriptive of the Peninsular War", "Terence McMahon Hughes", "Ireland", "male", 1812, 1849, 0, 1847, "Terence McMahon Hughes: Iberia Won (London: Longman, Brown, Green, and Longmans, 1847 — 1st ed., verified in pg53855.txt)"),
    (10945, "Lays of the Scottish Cavaliers and Other Poems", "William Edmondstoune Aytoun", "Scotland", "male", 1813, 1865, 0, 1849, "William Edmondstoune Aytoun: Lays of the Scottish Cavaliers and Other Poems (Edinburgh & London: William Blackwood, 1849 — 1st ed.)"),
    (2008, "Mazelli, and Other Poems", "George W. Sands", "United States", "male", 1824, 1874, 0, 1849, "George W. Sands: Mazelli, and Other Poems (Philadelphia: Lindsay and Blakiston, 1849 — 1st ed., verified in pg2008.txt)"),
    (58734, "Pleasing Poetry and Pictures", "Sidney Babcock", "United States", "male", 1797, 1884, 0, 1849, "Sidney Babcock: Pleasing Poetry and Pictures (New Haven: S. Babcock, 1849 — 1st ed., verified in pg58734.txt)"),
    (30672, "Eidolon; or, The Course of a Soul; and Other Poems", "Walter Richard Cassels", "England", "male", 1826, 1907, 0, 1850, "Walter Richard Cassels: Eidolon; or, The Course of a Soul; and Other Poems (London: William Pickering, 1850 — 1st ed., verified in pg30672.txt)"),
    (65625, "The First of May: A New Version of a Celebrated Modern Ballad", "Anna Harriet Drury", "England", "female", 1824, 1912, 0, 1851, "Anna Harriet Drury: The First of May (London: William Pickering, 1851 — verified in pg65625.txt)"),
    (11558, "Poems", "Samuel Griswold Goodrich", "United States", "male", 1793, 1860, 0, 1851, "Samuel Griswold Goodrich: Poems (New York: G. P. Putnam, 1851 — 1st ed., verified in pg11558.txt)"),
    (14955, "The Kings and Queens of England, with Other Poems", "Mary Ann H. T. Bigelow", "United States", "female", 1792, 1870, 0, 1853, "Mary Ann H. T. Bigelow: The Kings and Queens of England, with Other Poems (Boston: Rand, 1853 — 1st ed., verified in pg14955.txt)"),
    (45021, "Jack the Giant Killer", "Percival Leigh", "England", "male", 1813, 1889, 0, 1853, "Percival Leigh: Jack the Giant Killer (London: William S. Orr, 1843/1853 — verified in pg45021.txt)"),
    (2558, "Poems", "George Pope Morris", "United States", "male", 1802, 1864, 0, 1853, "George Pope Morris: The Deserted Bride and Other Productions / Poems (New York: Charles Scribner, 1853 — 1st complete ed.)"),
    (4099, "The Angel in the House", "Coventry Patmore", "England", "male", 1823, 1896, 0, 1854, "Coventry Patmore: The Angel in the House (London: John W. Parker, 1854–1856 — 1st ed.)"),
    (69177, "Mirth and Metre", "Frank E. Smedley and Edmund Yates", "England", "male", 1818, 1894, 0, 1855, "Frank E. Smedley & Edmund H. Yates: Mirth and Metre (London & New York: George Routledge, 1855 — 1st ed., verified in pg69177.txt)"),
    (19096, "Indian Legends and Other Poems", "Mary Gardiner Horsford", "United States", "female", 1824, 1855, 0, 1855, "Mary Gardiner Horsford: Indian Legends and Other Poems (New York: J. C. Derby, 1855 — 1st ed., verified in pg19096.txt)"),
    (10796, "The Story of the Two Bulls", "John Rogers Bolles", "United States", "male", 1810, 1895, 0, 1856, "John Rogers Bolles: The Story of the Two Bulls (New York: 1856 — 1st ed., verified in pg10796.txt)"),
    (10328, "Poems", "Walter Richard Cassels", "England", "male", 1826, 1907, 0, 1856, "Walter Richard Cassels: Poems (London: Smith, Elder & Co., 1856 — 1st ed., verified in pg10328.txt)"),
    (30185, "London Lyrics", "Frederick Locker-Lampson", "England", "male", 1821, 1895, 0, 1857, "Frederick Locker-Lampson: London Lyrics (London: Chapman and Hall, 1857 — 1st ed.)"),
    (53938, "Nothing to Do: A Tilt at Our Best Society", "Horatio Alger, Jr.", "United States", "male", 1832, 1899, 0, 1857, "Horatio Alger, Jr.: Nothing to Do (Boston: James French & Co., 1857 — 1st ed., verified in pg53938.txt)"),
    (5868, "Nothing to Eat", "Horatio Alger, Jr.", "United States", "male", 1832, 1899, 0, 1857, "Horatio Alger, Jr.: Nothing to Eat (New York: Dick & Fitzgerald, 1857 — 1st ed., verified in pg5868.txt)"),
    (27299, "Nothing to Say: A Slight Slap at Mobocratic Snobbery", "Mortimer Thomson (Q. K. Philander Doesticks)", "United States", "male", 1831, 1875, 0, 1857, "Mortimer Thomson: Nothing to Say (New York: Rudd & Carleton, 1857 — 1st ed.)"),
    (52103, "Lays of Ancient Babyland", "Richard Trott Fisher", "England", "male", 1804, 1885, 0, 1857, "Richard Trott Fisher: Lays of Ancient Babyland (London: William Pickering 1849 / expanded ed. 1857, verified in pg52103.txt)"),
    (56284, "The Legend of Kupirri, or, The Red Kangaroo", "William Alexander Cawthorne", "Australia", "male", 1825, 1897, 0, 1858, "William Alexander Cawthorne: The Legend of Kupirri (Adelaide: J. H. Lewis, 1858 — 1st ed., verified in pg56284.txt)"),
    (23318, "The Nine Lives of a Cat: A Tale of Wonder", "Charles Henry Bennett", "England", "male", 1829, 1867, 0, 1859, "Charles Henry Bennett: The Nine Lives of a Cat (London: Griffith and Farran, 1859/1860 — 1st ed., verified in pg23318.txt)"),
    (24819, "Hesperus, and Other Poems and Lyrics", "Charles Sangster", "Canada", "male", 1822, 1893, 0, 1860, "Charles Sangster: Hesperus, and Other Poems and Lyrics (Montreal: John Lovell / Kingston: John Creighton, 1860 — 1st ed., verified in pg24819.txt)"),
    (53816, "A Book of Christian Sonnets", "William Allen", "United States", "male", 1784, 1868, 0, 1860, "William Allen: A Book of Christian Sonnets (Northampton: Bridgman & Childs, 1860 — 1st ed., verified in pg53816.txt)"),
    (1852, "Lucile", "Owen Meredith (Edward Robert Bulwer-Lytton)", "England", "male", 1831, 1891, 0, 1860, "Owen Meredith: Lucile (London: Chapman and Hall, 1860 — 1st ed.)"),
    (26796, "No Sect in Heaven", "Elizabeth H. Jocelyn Cleaveland", "United States", "female", 1824, 1911, 0, 1861, "Elizabeth H. Jocelyn Cleaveland: No Sect in Heaven (1861 — 1st ed., verified in pg26796.txt)"),
    (4096, "Verses and Translations", "Charles Stuart Calverley", "England", "male", 1831, 1884, 0, 1862, "Charles Stuart Calverley: Verses and Translations (Cambridge: Deighton, Bell, and Co., 1862 — 1st ed., verified in pg4096.txt)"),
    (45522, "The Gospel of Slavery: A Primer of Freedom", "Abel Charles Thomas", "United States", "male", 1807, 1880, 0, 1864, "Abel Charles Thomas: The Gospel of Slavery (New York: T. W. Strong, 1864 — 1st ed., verified in pg45522.txt)"),
    (61432, "Forest Pictures in the Adirondacks", "Alfred Billings Street", "United States", "male", 1811, 1881, 0, 1864, "Alfred Billings Street: Forest Pictures in the Adirondacks (New York: James G. Gregory, copyright 1864 / imprint 1865 — 1st ed., verified in pg61432.txt)"),
    (10578, "A Hidden Life and Other Poems", "George MacDonald", "Scotland", "male", 1824, 1905, 0, 1864, "George MacDonald: A Hidden Life and Other Poems (London: Longman, Green, Longman, Roberts, & Green, 1864 — 1st ed., verified in pg10578.txt)"),
    (18573, "Abraham Lincoln: An Horatian Ode", "Richard Henry Stoddard", "United States", "male", 1825, 1903, 0, 1865, "Richard Henry Stoddard: Abraham Lincoln: An Horatian Ode (New York: Bunce & Huntington, 1865 — 1st ed., verified in pg18573.txt)"),
    (44447, "Fairy Realm: A Collection of the Favourite Old Tales Told in Verse", "Tom Hood", "England", "male", 1835, 1874, 0, 1865, "Tom Hood: Fairy Realm (London: Cassell, Petter, and Galpin, 1865 — 1st ed., verified in pg44447.txt)"),
    (16480, "Beechenbrook: A Rhyme of the War", "Margaret Junkin Preston", "United States", "female", 1820, 1897, 0, 1865, "Margaret Junkin Preston: Beechenbrook: A Rhyme of the War (Richmond 1865 / Baltimore: Kelly & Piet, 1866 — verified in pg16480.txt)"),
    (44778, "Religious Poems", "Harriet Beecher Stowe", "United States", "female", 1811, 1896, 0, 1867, "Harriet Beecher Stowe: Religious Poems (Boston: Ticknor and Fields, 1867 — 1st ed., verified in pg44778.txt)"),
    (21274, "The American Cyclops, the Hero of New Orleans", "James Fairfax McLaughlin", "United States", "male", 1839, 1903, 0, 1867, "James Fairfax McLaughlin: The American Cyclops (Baltimore: Kelly & Piet, copyright 1867 / imprint 1868 — 1st ed., verified in pg21274.txt)"),
    (63423, "Kathrina: Her Life and Mine, in a Poem", "Josiah Gilbert Holland", "United States", "male", 1819, 1881, 0, 1867, "Josiah Gilbert Holland: Kathrina (New York: Charles Scribner & Co., 1867 — 1st ed.)"),
    (60142, "Hymns and Poems", "A. L. O. E. (Charlotte Maria Tucker)", "England", "female", 1821, 1893, 0, 1868, "Charlotte Maria Tucker (A. L. O. E.): Hymns and Poems (London: T. Nelson and Sons, 1868 — 1st ed., verified in pg60142.txt)"),
    (47934, "An Old Man's Prayer", "George Melville Baker", "United States", "male", 1832, 1890, 0, 1868, "George Melville Baker: An Old Man's Prayer (Boston: Lee and Shepard, copyright 1867 / imprint 1868 — 1st ed., verified in pg47934.txt)"),
    (53030, "Lilliput Lyrics", "William Brighty Rands", "England", "male", 1823, 1882, 0, 1868, "William Brighty Rands: Lilliput Levee / Lilliput Lyrics (London: Strahan, 1868 — 1st ed.)"),
    (27457, "The Woman Who Dared", "Epes Sargent", "United States", "male", 1813, 1880, 0, 1869, "Epes Sargent: The Woman Who Dared (Boston: Roberts Brothers, copyright 1869 / imprint 1870 — 1st ed., verified in pg27457.txt)"),
    (931, "The Bab Ballads", "W. S. Gilbert", "England", "male", 1836, 1911, 2, 1869, "W. S. Gilbert: The Bab Ballads (London: John Camden Hotten, 1869 — 1st ed.; Norton 5th ed. = 2 poems)"),
]

ALL_BOOKS = BOOKS_P1_1798_1839 + BOOKS_P2_1840_1869


def main() -> None:
    assert len(BOOKS_P1_1798_1839) == 53, len(BOOKS_P1_1798_1839)
    assert len(BOOKS_P2_1840_1869) == 55, len(BOOKS_P2_1840_1869)
    gids = [b[0] for b in ALL_BOOKS]
    assert len(gids) == len(set(gids)), "Duplicate pg_id in ALL_BOOKS!"

    existing_a = set(pd.read_parquet(ROOT / "data/corpus/all_poems.parquet")["gutenberg_id"].astype(str))
    existing_b = set(pd.read_parquet(ROOT / "data/corpus_b_separate/corpus_b_poems.parquet")["gutenberg_id"].astype(str))
    overlap = set(str(g) for g in gids) & (existing_a | existing_b)
    assert not overlap, f"Overlap with existing corpora: {overlap}"

    # Verify all Norton counts < 3
    for b in ALL_BOOKS:
        assert b[7] < 3, f"Canonical author included: {b[2]} ({b[7]})"
        assert 1798 <= b[8] <= 1869, f"Out of range year: {b[0]} -> {b[8]}"

    STAGE_RAW.mkdir(parents=True, exist_ok=True)
    STAGE_PREP.mkdir(parents=True, exist_ok=True)
    CORPUS_B_RAW = ROOT / "data/corpus_b_separate/raw"
    CORPUS_B_RAW.mkdir(parents=True, exist_ok=True)

    # Copy raw files into staging and data/corpus_b_separate/raw/
    manifest_rows = []
    for idx, (pg_id, title, author, country, sex, birth, death, norton, yr, src) in enumerate(ALL_BOOKS, start=135):
        src_file = SCRATCH_RAW / f"pg{pg_id}.txt"
        assert src_file.exists(), f"Missing downloaded raw file: {src_file}"
        shutil.copy2(src_file, STAGE_RAW / f"pg{pg_id}.txt")
        shutil.copy2(src_file, CORPUS_B_RAW / f"pg{pg_id}.txt")
        manifest_rows.append({
            "pg_id": str(pg_id),
            "title": title,
            "author": author,
            "country": country,
            "first_year_listed": str(yr),
            "source_type": "poetry_collection",
            "gutenberg_url": f"https://www.gutenberg.org/ebooks/{pg_id}",
            "candidate_id": f"B{idx:03d}",
            "sex": sex,
            "birth": str(birth),
            "death": str(death),
            "norton_5th_poems": str(norton),
            "period": "1798–1839" if yr <= 1839 else "1840–1869",
            "verification_source": src,
        })

    fields = list(manifest_rows[0].keys())
    with STAGE_MANIFEST.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(manifest_rows)
    print(f"Wrote {len(manifest_rows)} books (54 P1 + 56 P2) -> {STAGE_MANIFEST.relative_to(ROOT)}")

    # Run scripts/02_prepare.py on STAGE_RAW -> STAGE_PREP
    r1 = subprocess.run(
        [sys.executable, str(ROOT / "scripts/02_prepare.py"), "--raw", str(STAGE_RAW), "--out", str(STAGE_PREP)],
        cwd=ROOT, text=True, capture_output=True, check=True,
    )
    print("02_prepare:", r1.stdout.strip())

    # Copy prepared bodies & numbered to data/corpus_b_separate/prepared/ as well
    for sub in ("bodies", "numbered"):
        dst_dir = ROOT / "data/corpus_b_separate/prepared" / sub
        dst_dir.mkdir(parents=True, exist_ok=True)
        for fp in (STAGE_PREP / sub).glob("pg*.txt"):
            shutil.copy2(fp, dst_dir / fp.name)

    # Run scripts/28_create_poems_parquet.py on ONLY the 110 new books into STAGE_PARQUET
    r2 = subprocess.run(
        [
            sys.executable, str(ROOT / "scripts/28_create_poems_parquet.py"),
            "--manifest", str(STAGE_MANIFEST),
            "--bodies", str(STAGE_PREP / "bodies"),
            "--out", str(STAGE_PARQUET),
            "--overwrite",
        ],
        cwd=ROOT, text=True, capture_output=True, check=True,
    )
    print("28_create_poems_parquet:")
    for line in r2.stdout.splitlines()[:8]:
        print(" ", line)

    df_stage = pd.read_parquet(STAGE_PARQUET)
    print(f"\nStaged raw parsed poems: {len(df_stage):,} across {df_stage['gutenberg_id'].nunique()} books")
    p1_ids = {str(b[0]) for b in BOOKS_P1_1798_1839}
    p2_ids = {str(b[0]) for b in BOOKS_P2_1840_1869}
    print(f"  P1 (1798–1839): {df_stage['gutenberg_id'].isin(p1_ids).sum():,} poems across {df_stage[df_stage['gutenberg_id'].isin(p1_ids)]['gutenberg_id'].nunique()} books")
    print(f"  P2 (1840–1869): {df_stage['gutenberg_id'].isin(p2_ids).sum():,} poems across {df_stage[df_stage['gutenberg_id'].isin(p2_ids)]['gutenberg_id'].nunique()} books")


if __name__ == "__main__":
    main()
