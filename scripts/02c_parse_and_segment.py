#!/usr/bin/env python3
"""Segment prepared Gutenberg texts into poem spans and cached parsed JSON files.

Reads from data/prepared/bodies and manifests/corpus_B_broad_150.csv.
Outputs:
  - data/drafts/poem_spans_draft.csv (unverified proposals)
  - data/drafts/parsed_cache/pg<ID>_parsed.json (structured clean poem records for future use)
"""
from __future__ import annotations
import csv, json, re, sys, unicodedata
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.dates import resolve_poem_date

ROMAN_NUMS = {
    'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
    'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15, 'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20,
    'XXI': 21, 'XXII': 22, 'XXIII': 23, 'XXIV': 24, 'XXV': 25, 'XXVI': 26, 'XXVII': 27, 'XXVIII': 28, 'XXIX': 29, 'XXX': 30,
    'XXXI': 31, 'XXXII': 32, 'XXXIII': 33, 'XXXIV': 34, 'XXXV': 35, 'XXXVI': 36, 'XXXVII': 37, 'XXXVIII': 38, 'XXXIX': 39, 'XL': 40,
    'XLI': 41, 'XLII': 42, 'XLIII': 43, 'XLIV': 44, 'XLV': 45, 'XLVI': 46, 'XLVII': 47, 'XLVIII': 48, 'XLIX': 49, 'L': 50,
    'LI': 51, 'LII': 52, 'LIII': 53, 'LIV': 54, 'LV': 55, 'LVI': 56, 'LVII': 57, 'LVIII': 58, 'LIX': 59, 'LX': 60,
    'LXI': 61, 'LXII': 62, 'LXIII': 63, 'LXIV': 64, 'LXV': 65, 'LXVI': 66, 'LXVII': 67, 'LXVIII': 68, 'LXIX': 69, 'LXX': 70,
    'LXXI': 71, 'LXXII': 72, 'LXXIII': 73, 'LXXIV': 74, 'LXXV': 75, 'LXXVI': 76, 'LXXVII': 77, 'LXXVIII': 78, 'LXXIX': 79, 'LXXX': 80,
    'LXXXI': 81, 'LXXXII': 82, 'LXXXIII': 83, 'LXXXIV': 84, 'LXXXV': 85, 'LXXXVI': 86, 'LXXXVII': 87, 'LXXXVIII': 88, 'LXXXIX': 89, 'XC': 90,
    'XCI': 91, 'XCII': 92, 'XCIII': 93, 'XCIV': 94, 'XCV': 95, 'XCVI': 96, 'XCVII': 97, 'XCVIII': 98, 'XCIX': 99, 'C': 100
}

ROMAN_RE = re.compile(r'^[IVXLCDM\s\.]+$', re.I)

BACK_MATTER_WORDS = {
    'NOTES', 'FOOTNOTES', 'GLOSSARY', 'INDEX', 'INDEX OF FIRST LINES',
    'INDEX TO TITLES', 'CORRECTIONS', '_FINIS_', 'FINIS', 'END', 'END.', 'ADVERTISEMENTS',
    'THE END', 'THE END.', 'TRANSCRIBERS NOTES', 'TRANSCRIBER NOTES',
    'TRANSCRIBERS NOTE', 'TRANSCRIBER NOTE', 'NOTES ON THE TEXT',
    'NOTES ON THE TEXT AND ITS PUNCTUATION', 'TEXTUAL NOTES', "EDITOR'S NOTES", 'EDITORS NOTES'
}

DISCARD_HEADINGS = {
    'ARGUMENT', 'CONTENTS', 'TABLE OF CONTENTS', 'PAGE', 'PREFACE', 'INTRODUCTION',
    'MEMOIR', 'NOTES', 'FOOTNOTES', 'GLOSSARY', 'INDEX', 'INDEX OF FIRST LINES',
    'INDEX TO TITLES', 'CORRECTIONS', 'APPENDIX', 'ERRATA', 'EPISTLES', 'SONNETS',
    'POEMS', 'TALES', 'BALLADS', 'MISCELLANEOUS POEMS', 'LIST OF ILLUSTRATIONS',
    'SECONDLY', 'IMPRIMIS', 'ILLUSTRATION', 'ILLUSTRATIONS',
    'COPYRIGHT', 'DEDICATION', 'LIFE OF KEATS', 'NOTE ON ADVERTISEMENT', 'ADVERTISEMENTS',
    'PROSE WORKS', 'BIBLIOGRAPHY', 'CONTEMPORARY AUTHORS', "CHRONOLOGICAL LIST OF ARNOLD'S WORKS",
    'A SHORT LIFE OF ARNOLD', 'ARNOLD THE POET', 'ARNOLD THE CRITIC',
    'CHRONOLOGY OF MRS HEMANS’ LIFE AND WORKS', 'ADVERTISEMENT', 'FIRST VOICE', 'SECOND VOICE',
    'THIRD VOICE', 'FOURTH VOICE',
    'FOSTER-MOTHER', 'MARIA', 'TRISTRAM', 'ISEULT OF IRELAND', 'ISEULT OF BRITTANY',
    'THE CASTLE', 'THE CHURCH', 'THE TOMB', 'A YOUTH. CIRCE', 'AN EPISODE', 'A DRAMATIC FRAGMENT',
    'NOTE (1845)', 'PISA, JUNE 22, 1821.', 'PISA, JUNE 22, 1821', 'THE SIEGE OF VALENCIA',
    'THE SIEGE OF VALENCIA. A DRAMATIC POEM.', 'THE VESPERS OF PALERMO', 'DE CHATILLON',
    'DE CHATILLON; OR, THE CRUSADERS.', 'ABBREVIATIONS USED IN THE NOTES.', 'NOTES.',
    'BEATRICE', 'LUCRETIA', 'CAMILLO', 'ORSINO', 'CHORUS',
    'PROMETHEUS', 'MERCURY', 'HERCULES', 'GIACOMO', 'BERNARDO', 'MARZIO',
    'OLIMPIO', 'SAVELLA', 'CARDINAL CAMILLO', 'FIRST GUEST', 'SECOND GUEST',
    'THIRD GUEST', 'THE CENCI', 'DRAMATIS PERSONAE', 'DRAMATIS PERSONÆ',
    'ULYSSES', 'SILENUS', 'CYCLOPS', 'ASIA', 'CYPRIAN', 'MAHMUD', 'DAEMON',
    'SEMICHORUS 1', 'SEMICHORUS 2', 'IONE', 'MEPHISTOPHELES', 'PURGANAX',
    'CENCI', 'DEMOGORGON', 'KING', 'THE EARTH', 'SWELLFOOT', 'JUSTINA',
    'TRANSCRIBER\'S NOTE', 'TRANSCRIBER NOTES', 'TRANSCRIBER CHANGES',
    'INTRODUCTION TO LYRICS OF LOWLY LIFE', 'THREE EARLY DRAFTS OF THE PREFACE',
    'SHELLEY\'S NOTES', 'NOTE BY MRS. SHELLEY', 'NOTES BY MRS. SHELLEY',
    'POSTHUMOUS POEMS', 'FRAGMENTS OF AN UNFINISHED DRAMA',
    # Dramatic dialogue speaker cues (verse dramas / dramatic dialogues)
    'CUCHULLAIN', 'BARACH', 'HAMILTON', 'BURR', 'ABINOAH', 'MOSES', 'SIR PETER',
    'JOHN CURZON', 'SIR LAMBERT', 'GUESCLIN', 'CLISSON', 'SQUIRE', 'ALICE',
    'THE WITCH', 'RAPUNZEL', 'THE PRINCE', 'AN ANGEL', 'SIR BORS', 'GALAHAD',
    'SIR GALAHAD', 'SIR OZANA', 'GUENDOLEN', 'KING SEBALD', 'SIR GUY', 'SIR LAUNCELOT',
    'THE DAMOZELS', 'LADY LOUISE', 'LADY ALICE', 'FATHER JOHN', 'MAIDEN MARY',
    'KNIGHT ROLAND', 'THE REAPERS', 'OMNES', 'POLITIAN', 'CASTIGLIONE', 'ALESSANDRA',
    'BALDAZZAR', 'LALAGE', 'DUKE', 'MONK', 'PRIEST', 'PAGE', 'HERALD', 'MESSENGER',
    'SOLDIER', 'VOICE', 'VOICES', 'FIRST VOICE', 'SECOND VOICE', 'THIRD VOICE',
    'FOURTH VOICE', 'CHORUS', 'SEMI-CHORUS', 'SEMICHORUS', 'SEMI-CHORUS 1', 'SEMI-CHORUS 2',
    # Editorial prose & notes
    'NOT JOHN MCCRAE', 'NOT JOHN MCCRAE?', 'AN ESSAY IN CHARACTER', 'I. IN FLANDERS FIELDS',
    'II. WITH THE GUNS', 'IV. GOING TO THE WARS', 'V. SOUTH AFRICA', 'VI. CHILDREN AND ANIMALS',
    'IX. DEAD IN HIS PRIME', 'NOTES TO AL AARAAF', 'SCENES FROM POLITIAN', 'SCENES FROM “POLITIAN”',
    'TENNYSON’S POEMS', 'TENNYSONS POEMS', 'A LIST OF BOOKS', 'MISCELLANEOUS',
    'PERCY B. SHELLEY', 'PERCY B. SHELLEY.', 'INTRODUCTORY NOTE', 'INTRODUCTORY NOTE.',
    'PREFACE TO THE CENCI', 'CANCELLED FRAGMENTS OF JULIAN AND MADDALO', 'CANCELLED FRAGMENTS',
    'SCITUATE, JUNE, 1895', 'GERARD M. HOPKINS JULY 24, 1866', 'NOTE ON THE TEXT', 'NOTES ON THE TEXT',
    'CRITICAL EXTRACTS FROM REVIEWS', 'CRITICAL EXTRACTS FROM REVIEWS.',
    'CHARLOTTE PORTER', 'HELEN A. CLARKE', 'CHARLOTTE PORTER HELEN A. CLARKE', 'CHARLOTTE PORTER AND HELEN A. CLARKE',
    'TALES AND HISTORIC SCENES', 'TALES AND HISTORIC SCENES.', 'TALES AND HISTORIC SCENES: SECOND SERIES',
    'SECOND SERIES', 'SECOND SERIES.', 'FIRST SERIES', 'FIRST SERIES.',
    'PART FIRST', 'PART SECOND', 'PART THIRD', 'PART FOURTH', 'PART FIFTH', 'PART SIXTH',
    'CANTO FIRST', 'CANTO SECOND', 'CANTO THIRD', 'CANTO FOURTH', 'CANTO FIFTH',
    # Publisher & printer paratext, bibliographies & collection section dividers
    'FREDERICK A. STOKES COMPANY', 'PRINTED AT THE COMPLETE PRESS', 'THE COMPLETE PRESS',
    'PRINTED IN ENGLAND AT', 'PRINTED IN ENGLAND', 'PRINTED BY',
    'PROSE', 'SOME BOOKS BY AMY LOWELL', 'SOME BOOKS', 'CHATTO & WINDUS',
    'WRITTEN AT THE LYCEUM THEATRE', 'PART ONE', 'PART TWO', 'PART THREE', 'PART FOUR', 'PART FIVE',
    'BOOK ONE', 'BOOK TWO', 'BOOK THREE', 'BOOK FOUR', 'BOOK FIVE',
    'FIRST PART', 'SECOND PART', 'THIRD PART', 'SECTION ONE', 'SECTION TWO',
    'CABINET EDITIONS OF THE POETS',
    # Dramatic titles and character dialogue speech cues
    'FIRST PUPIL', 'SECOND PUPIL', 'THIRD PUPIL', 'FOURTH PUPIL', 'FIFTH PUPIL',
    'WISE MAN', 'TEIGUE', 'BRIDGET', 'ANGEL', 'THE PERSONS OF THE PLAY', 'THE HOUR-GLASS',
    'A BOAR', 'SECOND BOAR', 'THE SWINE', 'IONA TAURINA', 'MAMMON', 'DAKRY', 'LAOCTONOS',
    'ST. WINEFRED\'S WELL', 'SEBASTIAN OF PORTUGAL', 'SCENES FROM THE MAGICO PRODIGIOSO',
    'SCENES FROM THE “MAGICO PRODIGIOSO”', 'SCENES FROM THE FAUST OF GOETHE', 'SCENES FROM TASSO'
}

START_LINE_OVERRIDES: Dict[str, int] = {
    '1019': 16,      # Brontë volume: first actual poem follows the author divider
    '136': 151,      # Stevenson: contents lists end at line 144; poem I starts at line 151
    '261': 140,      # Keats: contents and permissions end before the first poem at line 140
    '1021': 302,     # Vachel Lindsay: contents end before The Congo at line 302
    '16776': 334,    # Ella Wheeler Wilcox: title/contents/illustration list ends before poem text
    '13364': 965,    # Matthew Arnold: Justus Castleman's 964-line introduction and bibliography
    '66785': 1103,   # Felicia Hemans: 890-line TOC and 200-line biographical chronology
    '9622': 135,     # Lyrical Ballads: TOC ends at line 132
    '8209': 35,      # Keats 1817: Dedication sonnet starts at line 35
    '6815': 40,      # Isabella Crawford: Dedication ends at line 39, Old Spookses' Pass at line 40
    '70266': 74,     # Mary Robinson: Lyrical Tales starts at line 74 ALL ALONE (skips TOC and ERRATA)
    '75578': 311,    # Eugene Field: Poems of Childhood starts at line 312 WITH TRUMPET AND DRUM (skips TOC/copyright/illustrations)
    '77442': 224,    # Countee Cullen: The Black Christ starts at line 225 To the Three for Whom the Book (skips title/adverts/contents)
    '27731': 62,     # Witter Bynner: The New World starts at line 62 (skips advertisements/copyright/dedication)
    '76996': 799,    # Edgar Allan Poe: The Poems starts at line 799 THE RAVEN (skips 800-line biographical memoir)
    '5625': 535,     # E. Pauline Johnson: Flint and Feather starts at line 536 OJISTOH (skips Watts-Dunton memoir)
    '70950': 341,    # Alfred Tennyson: In Memoriam A.H.H. starts line 341 (skips Moxon publisher ads and title page lines 1-340)
    '591': 226,      # Sara Teasdale: Flame and Shadow starts line 226 Blue Squills (skips TOC)
    '33417': 876,    # Bliss Carman: Later Poems starts line 876 Vestigia (skips Hathaway appreciation & TOC)
    '66889': 1959,   # Isaac Rosenberg: Poems starts line 1959 POEMS FROM CAMP AND TRENCH (skips memoir and Moses play)
    '30652': 76,     # W. B. Yeats: In the Seven Woods starts line 76 (skips title page, ads, Macmillan copyright lines 1-75)
    '74745': 14,     # Langston Hughes: The Weary Blues starts line 14 (skips front transcriber's note lines 1-13)
    '3011': 108,     # Walter Scott: The Lady of the Lake starts line 108 CANTO FIRST (skips Rolfe 1883 preface lines 1-107)
    '45280': 39,     # Oliver Wendell Holmes: One-Hoss Shay starts line 39 The Deacon's Masterpiece (skips Stokes publisher imprint)
    '25153': 148,    # Longfellow: Tales of a Wayside Inn starts line 148 Prelude (skips 145-line TOC)
    '68353': 156,    # Dorothy Parker: Enough Rope starts line 156 (skips title/dedication/TOC; unrolls Part One/Two into poems)
    '2817': 127,     # James Joyce: Chamber Music starts line 127 I (skips cover, title, contents lines 1-126)
    '32233': 147,    # W. B. Yeats: The Wind Among the Reeds starts line 147 (skips Meredith Bach / PGDP credits lines 5-40 and TOC lines 42-146)
    '17393': 428,    # Robert Browning: Men and Women skips Charlotte Porter & Helen A. Clarke 427-line intro
    '70543': 163,    # Countee Cullen: Color starts line 164 To You Who Read My Book (skips title/copyright/dedication/TOC)
    '18242': 75,     # Bliss Carman: Behind the Arras starts line 78 (skips title/copyright/TOC/dedication leaf)
    '4399': 34,      # Edna St. Vincent Millay: A Few Figs from Thistles skips permissions note lines 26-31
    '3026': 25,      # Robert Frost: North of Boston starts line 25 THE PASTURE (skips TOC at line 37)
    '23538': 82,     # Ezra Pound: Hugh Selwyn Mauberley starts line 82 E.P. ODE POUR SELECTION (skips TOC lines 46-77)
    '5131': 32,      # Lord Byron: Childe Harold's Pilgrimage starts line 32 TO IANTHE (skips List of Contents lines 21-27)
    '64989': 354,    # Claude McKay: Harlem Shadows starts line 354 THE EASTER FLOWER (skips Eastman Intro & Author's Word)
    '9870': 25,      # Stephen Crane: War is Kind starts line 25 (skips Drawings by Will Bradley credit)
}

END_LINE_OVERRIDES: Dict[str, int] = {
    '8209': 2140,    # John Keats 1817: cuts off Gutenberg corrections lines 2141-2180
    '28665': 1653,   # H.D.: Sea Garden cuts off Chiswick press colophon and Transcriber's Notes lines 1654-1675
    '76996': 3819,   # Edgar Allan Poe: cuts off NOTES TO AL AARAAF (line 3820), SCENES FROM POLITIAN, and prose letters
    '23684': 4122,   # John Keats 1820: cuts off THE END, NOTE, and Robertson editorial commentary lines 4123-6196
    '70266': 4297,   # Mary Robinson: cuts off _END._ and publisher advertisements lines 4298-4378
    '591': 2328,     # Sara Teasdale: cuts off [End of original text.] and biographical notes lines 2329-2373
    '33417': 6598,   # Bliss Carman: cuts off printer colophon at line 6600 to end
    '70950': 4325,   # Alfred Tennyson: In Memoriam cuts off THE END. and printer imprint lines 4326-4333
    '353': 966,      # John McCrae: cuts off Sir Andrew Macphail's 2500-line biographical prose essay lines 968-3545
    '30652': 803,    # W. B. Yeats: cuts off ON BAILE'S STRAND: A PLAY lines 804-2287
    '36865': 1930,   # W. B. Yeats: Responsibilities cuts off THE HOUR-GLASS: A PLAY lines 1938-3260 and subsequent notes
    '4800': 56637,   # Percy Shelley: cuts off NOTES ON THE TEXT AND ITS PUNCTUATION lines 56638-61000
    '18242': 2411,   # Bliss Carman: cuts off Scituate date and transcriber's note lines 2412-2440
    '22403': 3040,   # Gerard M. Hopkins: cuts off Bridges' Editor's Notes and correspondence lines 3041-4560
    '70543': 2144,   # Requiescam: cuts off transcriber's notes lines 2145-2170
    '74745': 1686,   # Langston Hughes: cuts off back transcriber's notes lines 1687-1720
    '3011': 6003,    # Walter Scott: The Lady of the Lake ends line 6003 (skips Rolfe 1883-1884 notes apparatus lines 6004-12555)
    '66785': 71720,  # Felicia Hemans: cuts off trailing General Index lines 71721-75211
    '23394': 3378,   # D. H. Lawrence: Look! We Have Come Through! cuts off Complete Press colophon lines 3379-3404
    '841': 6650,     # Amy Lowell: Men, Women and Ghosts cuts off Some Books by Amy Lowell & Prose bibliography lines 6651-6682
    '25153': 4284,   # Longfellow: Tales of a Wayside Inn cuts off Ticknor and Fields 1330-line publisher catalog lines 4285-5621
    '72985': 1790,   # W. B. Yeats: The Tower cuts off trailing NOTES prose endnotes lines 1791-1845
    '4010': 7064,    # Walter Scott: Marmion cuts off Cassell & Company colophon lines 7065-7070
    '59988': 2239,   # Henry David Thoreau: Poems of Nature cuts off Constable colophon & footnotes lines 2240-2302
}

EMBEDDED_LONG_POEMS: Dict[str, List[Tuple[int, int, str]]] = {
    '8209': [(1702, 2140, 'Sleep and Poetry')],
    '15652': [
        (8642, 12446, 'Miss Kilmansegg and Her Precious Leg: A Golden Legend'),
        (18766, 18943, 'The Volunteer'),
    ],
    '25153': [(1448, 3292, "The Musician's Tale: The Saga of King Olaf")],
    '70266': [
        (692, 1116, 'The Lascar: In Two Parts'),
        (3607, 4296, 'Golfre: A Gothic Swiss Tale in Five Parts'),
    ],
    '841': [(1264, 2373, 'The Cremona Violin')],
    '72985': [(1114, 1164, 'The Hero, The Girl, and The Fool')],
    '72987': [
        (80, 186, 'Michael Robartes and the Dancer'),
        (242, 311, 'An Image from a Past Life'),
    ],
    '78743': [
        (326, 360, 'The Plot against the Giant'),
        (2979, 3004, 'Colloquy with a Polish Aunt'),
    ],
    '75578': [(1451, 1545, 'Cobbler and Stork')],
    '41162': [(1386, 1420, 'Alba Belingalis')],
    '18242': [(745, 804, 'The Cruise of the Galleon')],
    '16950': [(1447, 1533, 'The Hour and the Ghost')],
    '5625': [(3629, 3724, "Autumn's Orchestra")],
    # Source contents confirm these long numbered sequences are single works.
    '76716': [(152, 3144, 'The Palace of Fantasy')],
    '71008': [(10089, 10312, 'Charades')],
    '12413': [
        (847, 883, "Ballade of Summer's Sleep"),
        (1548, 1584, "A Ballade of Waiting"),
    ],
}

MONOLITHIC_TITLES = {
    'marmion: a tale of flodden field',
    'the lady of the lake',
    'childe harold\'s pilgrimage',
    'lalla rookh',
    'endymion: a poetic romance',
    'don juan',
    'evangeline: a tale of acadie',
    'the princess',
    'the song of hiawatha',
    'aurora leigh',
    'idylls of the king',
    'in memoriam',
    'in memoriam a.h.h.',
    'the hunting of the snark',
    'the story of sigurd the volsung and the fall of the niblungs',
    'the ballad of the white horse',
    'the waste land'
}

COLERIDGE_LB_TITLES = {
    'the rime of the ancyent marinere',
    'the rime of the ancient mariner',
    'the foster-mother\'s tale',
    'the nightingale',
    'the dungeon',
    'love'
}

def is_discard_heading(c: str) -> bool:
    if not c:
        return True
    c_upper = c.upper()
    if c_upper in DISCARD_HEADINGS:
        return True
    if re.match(r'^(?:PART|BOOK|SECTION|CANTO)\s+(?:ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN|FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|[IVXLCDM]+|\d+)\.?$', c_upper):
        return True
    if re.match(r'^(?:FIRST|SECOND|THIRD|FOURTH)\s+SERIES\.?$', c_upper):
        return True
    if re.match(r'^(?:CRITICAL\s+EXTRACTS|TALES\s+AND\s+HISTORIC\s+SCENES)\b', c_upper):
        return True
    if re.match(r'^(?:CHARLOTTE\s+PORTER|HELEN\s+A\.?\s+CLARKE)\b', c_upper):
        return True
    if any(c_upper.startswith(prefix) for prefix in (
        'NOTES ON', 'NOTE ON', 'COPYRIGHT', 'BY ', 'DRAWINGS BY', 'CHORUS',
        'INDEX ', 'ERRATA', 'ADVERTISEMENT', 'PREFACE', 'MEMOIR', 'LIFE OF',
        'TRANSCRIBER', 'DRAMATIS PERSONA', 'ANNOTATION', 'CRITICAL ANNOTATION', 'ANNOTATIONS ON'
    )):
        return True
    if re.search(r'^(?:[‘\'"]?\s*(?:PISA|ROME|FLORENCE|FIESOLE|LONDON|PARIS|CAMBRIDGE|OXFORD|SCITUATE|EDINBURGH|GENEVA|NAPLES)[,\s]+(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|\d))', c_upper):
        return True
    return False

def norm_author_id(name: str) -> str:
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode('ascii')
    s = re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_').lower()
    return s

def clean_heading_text(s: str) -> str:
    s = re.sub(r'\[.*?\]', '', s)
    prev = None
    while prev != s:
        prev = s
        s = s.strip().strip('_*# \t"\'“”‘’.:;,!?°—–-')
    return s.strip()

def is_heading_style(raw_s: str) -> bool:
    s = raw_s.strip()
    if not s:
        return False
    indent = len(raw_s) - len(raw_s.lstrip(' \t'))
    clean = clean_heading_text(s)
    if not clean or len(clean.split()) > 16:
        return False
    # Reject captions or parentheticals
    if (s.startswith('(') and s.endswith(')')) or (s.startswith('（') and s.endswith('）')):
        return False
    if (s.startswith(('“', '"')) and s.endswith(('”', '"')) and len(s.split()) <= 10 and clean.endswith('.')):
        # Captions like “WHEN HE GOT UP AND STARED AROUND.”
        return False
    # Dedications indented 10+ spaces (e.g. "                              TO ELLEN TERRY")
    if indent >= 10 and re.match(r'^(?:TO\s+[A-Z]|DEDICATED\s+TO|INSCRIBED\s+TO)', clean, re.I):
        return False
    # Dramatic speaker prefix like 'ALICE:' or 'SIR PETER:' (permit colons in long poem titles like THE DEACON'S MASTERPIECE:)
    if s.endswith(':') and len(s.split()) <= 2 and not any(w in s.upper() for w in ('DEACON', 'TALE', 'STORY', 'SONNET', 'PART', 'BOOK', 'CANTO')):
        return False
    # Reject theatrical dialogue speaker cues and stage directions
    if re.match(r'^(?:[A-Z][A-Z\s\.\-]{1,25}:|[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s*:)\s*$', s):
        return False
    if re.match(r'^(?:FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH)\s+(?:PUPIL|BOAR|CITIZEN|VOICE|PRIEST|SWINE)\b', clean, re.I):
        return False
    if re.match(r'^(?:IONA TAURINA|PURGANAX|SWELLFOOT|MAMMON|DAKRY|LAOCTONOS|WISE MAN|TEIGUE|BRIDGET)\b', clean, re.I):
        return False
    if re.match(r'^(?:ENTER|EXIT|EXEUNT)\b', clean, re.I):
        return False
    if re.match(r'^(?:DRAMATIS PERSON|THE PERSONS OF THE PLAY|CHARACTERS OF THE PLAY)\b', clean, re.I):
        return False
    clean_no_apos = re.sub(r"['’]s\b", '', clean, flags=re.I)
    is_all_caps = clean_no_apos.isupper() and any(ch.isalpha() for ch in clean_no_apos)
    # A number of Gutenberg poetry headings put the closing underline before
    # editorial punctuation (e.g. ``_The FORTUNE-TELLER_,``).  Treat that
    # punctuation as outside the emphasis markup so the next work is not merged
    # into the preceding poem.
    is_underscored_title = bool(re.match(r'^[_\*][A-Za-z0-9\s,\'’"—\.\?!-]+[_\*][,.;:]?$', s))
    title_joiners = {'of', 'the', 'and', 'in', 'on', 'a', 'an', 'to', 'for', 'from', 'with', 'at', 'by', 'as', "o'", "o’", "d'", "d’"}
    is_centered_title = len(clean.split()) <= 6 and all(
        word.isupper() or word[0].isupper() or word.lower() in title_joiners for word in clean.split()
    )

    # Indentation rule: deeply indented lines (>= 6 spaces) cannot be headings unless ALL CAPS or underscored or centered title-cased
    if indent >= 6 and not is_all_caps and not is_underscored_title:
        # Check if it is a centered title-cased heading (e.g. 6-25 spaces indent, 1-6 words, title case)
        if not is_centered_title:
            return False

    # Punctuation rule: verse lines often end with punctuation; headings do not (allow comma if part of a title like 'Title, A Tale')
    if s.endswith((';', '—', '--')) and not is_all_caps:
        return False
    if s.endswith((',',)) and not (is_all_caps or re.search(r'^[_\*].+[_\*],?$', s)):
        return False
    if s.endswith(('!', '?')) and indent >= 2 and not is_underscored_title:
        return False

    if is_all_caps:
        return True
    if is_underscored_title:
        return True
    if clean.istitle():
        return True
    words = clean.split()
    if 1 <= len(words) <= 12 and all(w.isupper() or w[0].isupper() or w.lower() in ('of', 'the', 'and', 'in', 'on', 'a', 'an', 'to', 'for', 'from', 'with', 'at', 'by', 'as', "o'", "o’", "d'", "d’") for w in words):
        return any(ch.isalpha() for ch in clean)
    return False


def is_date_or_editorial_subtitle(raw_s: str) -> bool:
    """Date lines and parenthetical subtitles are metadata following a title."""
    clean = clean_heading_text(raw_s).strip("() ")
    clean = clean.strip("_* ")
    if re.fullmatch(r'(?:17|18|19|20)\d{2}[.]?', clean):
        return True
    return bool(re.fullmatch(
        r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+'
        r'\d{1,2}(?:st|nd|rd|th)?(?:,?\s+(?:17|18|19|20)\d{2})?[.]?', clean, re.I))

def is_verse_line(s: str) -> bool:
    if not s or s.isupper():
        return False
    # Reject table of contents lines with dot leaders or page numbers: e.g. "THE SAGA OF KING OLAF           71"
    if re.search(r'(\.{2,}|\s{2,}\d+$)', s):
        return False
    clean = re.sub(r'°?\d+$', '', s).strip(' \t=')
    if not (4 <= len(clean) <= 95):
        return False
    first_char = s.lstrip(' \t\"“\'‘`—([{:;«|')[:1]
    if not first_char:
        return False
    return first_char.isalpha() or first_char in '\"“\'‘`—([{«'

def skip_prose_or_blank(idx: int, lines: List[str], max_idx: int) -> int:
    """Advance index past blank lines, bracketed notes, and dedications."""
    while idx < max_idx:
        raw = lines[idx]
        s = raw.strip()
        if not s:
            idx += 1
            continue
        if s.startswith('['):
            while idx < max_idx and ']' not in lines[idx]:
                idx += 1
            idx += 1
            continue
        if (s.startswith('(') and s.endswith(')')) or is_date_or_editorial_subtitle(s):
            idx += 1
            continue
        # Dedication lines following a title: e.g. "TO ELLEN TERRY", "(To my mother)", "Inscribed to..."
        if re.match(r'^[_\*# \t\"\'“”‘’\(\[]*(?:TO\s+[A-Z]|DEDICATED\s+TO|INSCRIBED\s+TO)', s, re.I):
            idx += 1
            continue
        break
    return idx


def numbered_poem_sequence_headings(lines: List[str], start_idx: int, end_idx: int):
    """Recognize a long, consecutive Roman-numbered poem sequence.

    A single Roman numeral is ambiguous (it can mark a canto or stanza). A
    sequence of at least twenty consecutive numbers, each followed by a
    poem-sized verse block, is a strong collection-level signal. The returned
    positions include the printed number in each poem occurrence.
    """
    markers = []
    for i in range(max(0, start_idx), min(end_idx, len(lines))):
        label = clean_heading_text(lines[i]).upper()
        number = ROMAN_NUMS.get(label)
        if number is not None and re.fullmatch(r"[IVXLCDM]+", label):
            markers.append((i, number))
    if len(markers) < 20:
        return None
    # Extract strictly increasing consecutive sequence starting at 1
    seq_markers = []
    expected = 1
    for pos, num in markers:
        if num == expected:
            seq_markers.append((pos, num))
            expected += 1
    if len(seq_markers) < 20:
        return None
    # Reject accidental numeric lists and long-form divisions by requiring
    # short, verse-rich units throughout the run.
    for index, (position, _) in enumerate(seq_markers):
        stop = seq_markers[index + 1][0] if index + 1 < len(seq_markers) else end_idx
        unit_lines = [line.strip() for line in lines[position + 1:stop] if line.strip()]
        verse_lines = [line for line in unit_lines if is_verse_line(line)]
        if len(verse_lines) < 3 or len(" ".join(unit_lines).split()) < 15:
            return None
        if stop - position > 250:
            return None

    headings = []
    for position, number in seq_markers:
        title = str(number)
        cursor = position + 1
        while cursor < end_idx and not lines[cursor].strip():
            cursor += 1
        # Printed year lines such as the one below poem I are metadata, not
        # the poem title. Named titles are retained; otherwise the numeral is
        # a stable segment label and the source span remains authoritative.
        if cursor < end_idx and re.fullmatch(r"(?:17|18|19|20)\d{2}", lines[cursor].strip()):
            cursor += 1
            while cursor < end_idx and not lines[cursor].strip():
                cursor += 1
        if cursor < end_idx and is_heading_style(lines[cursor]):
            candidate = clean_heading_text(lines[cursor])
            if candidate and not ROMAN_RE.fullmatch(candidate.upper()) and not is_discard_heading(candidate.upper()):
                title = candidate
        headings.append((position, title))
    return headings


def _numbered_heading_is_contents_entry(lines: List[str], idx: int, end_idx: int) -> bool:
    """A run of numbered title-only lines before verse is a contents list."""
    if not re.match(r'^\s*\d{1,4}[.)]\s+\S', lines[idx]):
        return False
    previous = idx - 1
    while previous >= 0 and not lines[previous].strip():
        previous -= 1
    if previous >= 0 and re.match(r'^\s*\d{1,4}[.)]\s+\S', lines[previous]):
        return True
    nxt = idx + 1
    while nxt < end_idx and not lines[nxt].strip():
        nxt += 1
    return nxt < end_idx and bool(re.match(r'^\s*\d{1,4}[.)]\s+\S', lines[nxt]))


def _is_contents_listing_span(lines: List[str]) -> bool:
    """Recognize heading lists / TOCs / alphabetical indexes mistaken for verse."""
    items = [line.strip() for line in lines if line.strip()]
    if len(items) < 5:
        return False
    # Right-aligned or dot-leader page numbers (e.g. "THE FARMER'S BRIDE   11")
    page_num_lines = sum(
        bool(re.search(r'(?:\.{3,}\s*\d+|\s{3,}\d{1,4})\s*$', line))
        for line in lines if line.strip()
    )
    if page_num_lines / len(items) >= 0.35:
        return True
    # Indentation alone is common in verse stanzas and must not count as a
    # contents signal; require actual heading typography for most lines.
    title_like = sum(is_heading_style(line.strip()) and len(line.split()) <= 7 for line in lines if line.strip())
    no_sentence_ends = sum(not re.search(r'[.!?;:][\]”\"\'_]*$', line) for line in items)
    return len(items) >= 6 and title_like / len(items) >= 0.7 and no_sentence_ends / len(items) >= 0.8


def _is_unmistakable_paratext(title: str, span_lines: List[str]) -> bool:
    """Reject high-confidence editor, contents, and publisher matter, not topical poems."""
    clean_title = clean_heading_text(title).casefold()
    title_patterns = (
        r'^prefatory memoir\b', r'^preface\b', r'^notes? to page\b', r'^notes? to [\w\d]+\b',
        r'^introductory notice\b', r'^volumes already issued\b',
        r'^historical record of\b', r'^extracts from opinions of the press\b',
        r'\bprospectus\b',
        r'^biography and comment\b', r'^criticism,? etc\.?$', r'^end of the poems\b',
        r'^analysis of part\s+(?:[ivxlcdm]+|\d+)\b',
        r'^the sheldonian series of reprints and renderings\b',
        r'^archibald constable\s*&\s*co\b', r'^a word to the world\b',
        r'^\d+\. lecture on the english renaissance\b',
        r'^quid,? ingens nicotianum\b',
        r'^to the editor of (?:the )?(?:courier|times|morning chronicle)\b',
        r'^(?:[ivxlcdm]+[.)]?\s+)?introduction to (?:the )?(?:second series|biglow papers)\b',
        r'^children[’\']s books published\b', r'^works with illuminated titles\b',
        r'^the european library\b', r'^books reduced in price\b',
        r'^now publishing in\b', r'^just published\b',
        r'^with the approval of\b', r'^january,?\s+\d{4}.*\bcatalogue\b',
        r'\bedited with an introduction,? notes,? glossary\b',
        # Session audit additions: indexes, abbreviations, errata, biographical sketches,
        # back-matter page notes, classical translation headers, 5-act tragedies
        r'^(?:[ivxlcdm]+\.?\s+)?index\s+(?:of|to)\b',
        r'^abbreviations$',
        r'^errat(?:a|um)\b',
        r'^biographical\s+sketch\b',
        r'^page\s+\d+\.?$',
        r'^final\s+address\s+to\s+our\s+patrons\b',
        r'^translations?\s+from\s+(?:horace|homer|virgil|ovid|theocritus|lucretius|sophocles|catullus)\b',
        r'\b(?:a\s+)?tragedy\.?\s+in\s+five\s+acts\b',
        r'^preliminary\s+(?:note|mote)\b',
    )
    if any(re.search(pattern, clean_title, re.I) for pattern in title_patterns):
        return True
    # "The Catalogue" is a genuine satirical poem in one source; only treat
    # catalogue headings as paratext when the span itself advertises books.
    text = '\n'.join(span_lines)
    if re.search(r'(?i)\bsidenote\s*:', text):
        without_sidenotes = re.sub(r'(?is)\[\s*sidenote\s*:.*?\]', '', text)
        without_sidenotes = re.sub(
            r'(?is)(?<=\n)\s*sidenote\s*:.*?(?=\n\s*\n|$)', '', without_sidenotes
        )
        if sum(is_verse_line(line.strip()) for line in without_sidenotes.splitlines()) < 3:
            return True
    if re.match(r'(?is)^\s*end of the poems\b', text):
        return True
    preface_match = re.search(
        r'(?i)\bpreface\s+to\s+(?:the\s+)?(?:first|second|third|fourth|\d+)(?:\s+edition)?\b',
        text[:500],
    )
    if preface_match:
        before_preface = text[:preface_match.start()].splitlines()
        if sum(is_verse_line(line.strip()) for line in before_preface) < 3:
            return True
    nonempty = [line.strip() for line in text.splitlines() if line.strip()]
    if clean_title == 'the argument' and nonempty and re.match(r'(?i)^the argument\b', nonempty[0]):
        return True
    if re.search(r'(?is)\bnotices of an independent press\b', text[:500]):
        return True
    if clean_title == 'the biglow papers' and len(text.split()) < 40:
        return True
    if re.match(r'(?is)^\s*to the reader\b', text) and re.match(
        r'(?is)^\s*to the reader\b.{0,300}\n\s*\n\s*(?:this|the|in presenting|a trifle)\b', text
    ):
        return True
    if re.match(r'(?is)^\s*(?:\[\d+:\d+\]\s*)?.{0,100}LINENOTES\s*:', text):
        return True
    if re.search(r'(?i)\b(?:catalogue|catalog)\b', clean_title) and re.search(
        r'(?i)\b(?:price\s+\d|new edition|published by|books? (?:published|reduced)|illustrated with|cloth\b|morocco\b)', text
    ):
        return True
    if re.search(r'(?i)\b(?:transcriber[’\']s note|editor[’\']s note)\b', text[:700]):
        return True
    if re.search(r'(?i)\b(?:volumes already issued|price\s+\d+[sd]|published by|printed for|books published by|(?:new|revised|second|third) edition|advertisement)\b', text[:1_000]):
        return True
    if (re.search(r'(?i)\bedition\b', text[:1_000])
            and re.search(r'(?i)\bby\s+(?:sir|the|mr\.?|mrs\.?|rev\.?|dr\.?)\b', text[:1_000])
            and re.search(r'(?i)\b\d+\s*[sd]\b|\bprice\b', text[:1_000])):
        return True
    if (re.search(r'(?i)\b12mo\b', text[:1_000])
            and re.search(r'(?i)\b(?:pp\.|pages?)\s*\d+|\bprinted\s+in\b', text[:1_000])
            and re.search(r'(?i)\b(?:cloth|vellum|wrappers|paper)\b', text[:1_000])):
        return True
    if (re.search(r'(?i)\b12mo\b', text[:1_000])
            and re.search(r'(?i)\$\s*\d|\bprice\b', text[:1_000])
            and re.search(r'(?i)\b(?:cloth|leather|vellum|wrappers|muslin)\b', text[:1_000])):
        return True
    # Bookseller / publisher advertisements (8vo/12mo + muslin/boards/offers for sale)
    if (re.search(r'(?i)\b(?:12mo|8vo|fcap|crown\s+8vo)\b', text[:1_200])
            and re.search(r'(?i)\b(?:muslin|cloth|boards|calf|morocco|offers for sale|assortment of|books? can be had)\b', text[:1_200])):
        return True
    # Back-matter indexes (Index of First Lines / Index of Titles / Index to Biglow Papers)
    if re.search(r'(?im)^\s*(?:[ivxlcdm]+\.?\s+)?index\s+(?:of\s+(?:first\s+lines|titles)|to\s+)', text[:600]):
        return True
    # Editorial manuscript abbreviations & errata keys
    if (re.search(r'(?im)^\s*MS\.\s+[A-Z]', text[:600])
            and re.search(r'(?i)\b(?:preserved in the british museum|handwriting of|transcript)\b', text[:1_000])):
        return True
    # Prose endorsement / testimonial letters (Dear Sir:-- ... Yours truly / sincerely yours)
    if (re.search(r'(?i)\b(?:my\s+)?dear\s+sir\s*:?-+', text[:400])
            and re.search(r'(?i)\b(?:yours\s+truly|sincerely\s+yours|your\s+obedient\s+servant|with\s+esteem\s+and\s+respect)\b', text)):
        return True
    # Prose editorial note only (e.g. Poe NOTE (1845), or Page 425 note with <4 verse lines)
    if re.search(r'(?im)^\s*NOTE\s*\(\d{4}\)', text[:250]):
        return True
    # Orphaned illustration caption mis-parsed as a poem heading (ends with "] )
    if re.search(r'["”]\s*\]\s*$', title.strip()):
        return True
    # Copyright-only notice (e.g. "Entered according to Act of Congress...")
    if re.search(r'(?i)\bentered according to act of congress\b', text[:500]) and len(nonempty) <= 10:
        return True
    # Prose-only Argument / headnote (contains "Argument." heading and predominantly wrapped prose)
    if re.search(r'(?im)^\s*argument\.?\s*$', text[:500]):
        after_arg = text[re.search(r'(?im)^\s*argument\.?\s*$', text[:500]).end():].splitlines()
        if sum(is_verse_line(l.strip()) for l in after_arg) < 4:
            return True
    return False


def _publisher_backmatter_start(lines: List[str], start_idx: int, end_idx: int) -> int | None:
    """Find a clustered publisher catalogue after the poetry, not one stray phrase."""
    marker = re.compile(
        r'(?i)^\s*(?:.*\bprinted by\b|(?:annual )?catalogue\b|just published\b|'
        r'books? (?:published by|reduced in price)\b|children[’\']s books\b|'
        r'the canterbury poets\b|extracts from opinions of the press\b|'
        r'plan of publication\b|prospectus\b|new edition\b|price\s+\d)'
    )
    scan_from = max(start_idx + 20, int(len(lines) * 0.4))
    for idx in range(scan_from, min(end_idx, len(lines))):
        normalized = re.sub(r'[_*]', '', lines[idx])
        if not marker.search(normalized):
            continue
        nearby = sum(bool(marker.search(re.sub(r'[_*]', '', line)))
                           for line in lines[idx:min(end_idx, idx + 1_000)])
        if nearby >= 3:
            return idx
    return None

def _parse_book_lines(body_lines: List[str], book_meta: dict) -> List[Tuple[int, int, str]]:
    """Returns list of (start_line_1idx, end_line_1idx, poem_title)."""
    title_norm = book_meta.get('title', '').strip().lower()
    pg_id = str(book_meta.get('pg_id', '')).strip()

    # Apply END_LINE_OVERRIDES if specified
    end_body_idx = len(body_lines)
    if pg_id in END_LINE_OVERRIDES:
        end_body_idx = min(end_body_idx, END_LINE_OVERRIDES[pg_id])

    # Several collected poetry ebooks append a publisher's catalogue after
    # the final poem without a single "ADVERTISEMENTS" heading. Cut only when
    # multiple publication/price markers cluster together in the late source.
    publisher_start = _publisher_backmatter_start(body_lines, 0, end_body_idx)
    if publisher_start is not None:
        end_body_idx = min(end_body_idx, publisher_start)

    # 1. Front matter cutoff: identify where real poems start
    if pg_id in START_LINE_OVERRIDES:
        start_body_idx = START_LINE_OVERRIDES[pg_id] - 1
    else:
        # Check TOC
        toc_idx = -1
        for i in range(min(350, end_body_idx)):
            if re.match(r'^(contents|table of contents)\b', body_lines[i].strip(), re.I):
                toc_idx = i
                break
        start_body_idx = 0
        if toc_idx != -1:
            for i in range(toc_idx + 1, min(end_body_idx, toc_idx + 1500)):
                s = body_lines[i].strip()
                if re.match(r'^\*\s+\*\s+\*\s+\*', s):
                    start_body_idx = i + 1
                    break
                c = clean_heading_text(s).upper()
                if i > toc_idx + 10 and c and c not in BACK_MATTER_WORDS and not ROMAN_RE.match(c) and not is_discard_heading(c):
                    if (s.isupper() or s.istitle()) and len(s.split()) <= 12:
                        if not re.search(r'(\.{2,}|\b\d+$|_ib\._?$)', s):
                            verses = [body_lines[k].strip() for k in range(i+1, min(end_body_idx, i+10)) if body_lines[k].strip()]
                            if len(verses) >= 3 and sum(1 for v in verses if is_verse_line(v)) >= 2:
                                start_body_idx = i
                                break
        # Check Preface / Introduction
        for i in range(start_body_idx, min(start_body_idx + 500, end_body_idx)):
            c = clean_heading_text(body_lines[i]).upper()
            if c in ('PREFACE', 'INTRODUCTION', 'MEMOIR', 'ADVERTISEMENT'):
                for j in range(i + 1, min(end_body_idx, i + 1500)):
                    sj = body_lines[j].strip()
                    if re.match(r'^\*\s+\*\s+\*\s+\*', sj):
                        start_body_idx = j + 1
                        break
                    cj = clean_heading_text(sj).upper()
                    if cj and cj not in BACK_MATTER_WORDS and not ROMAN_RE.match(cj) and not is_discard_heading(cj) and j > i + 10:
                        if (sj.isupper() or sj.istitle()) and len(sj.split()) <= 12:
                            verses = [body_lines[k].strip() for k in range(j+1, min(end_body_idx, j+10)) if body_lines[k].strip()]
                            if len(verses) >= 3 and sum(1 for v in verses if is_verse_line(v)) >= 2:
                                start_body_idx = j
                                break
                break
        # Strip title page metadata if start_body_idx is still 0
        if start_body_idx == 0:
            for i in range(min(80, end_body_idx)):
                s = body_lines[i].strip()
                if not s or re.search(r'^(produced by|transcribed|copyright|edition|london|new york|edinburgh)\b', s, re.I):
                    continue
                if s.lower() == title_norm:
                    continue
                c = clean_heading_text(s).upper()
                if (s.isupper() or s.istitle()) and 1 <= len(s.split()) <= 8:
                    verses = [body_lines[k].strip() for k in range(i+1, min(end_body_idx, i+10)) if body_lines[k].strip()]
                    if len(verses) >= 3 and sum(1 for v in verses if is_verse_line(v)) >= 2:
                        start_body_idx = i
                        break

    # 2. Back matter cutoff: search backwards from end of file, strictly after start_body_idx
    min_back_idx = max(start_body_idx + 20, int(len(body_lines) * 0.5))
    for i in range(end_body_idx - 1, min_back_idx, -1):
        s = body_lines[i].strip()
        if not s:
            continue
        if re.search(r'end of (the )?project gutenberg', s, re.I):
            end_body_idx = i
            continue
        c = clean_heading_text(s).upper()
        if c in BACK_MATTER_WORDS and i > min_back_idx:
            pb = (i == 0 or not body_lines[i-1].strip())
            nb = (i == len(body_lines)-1 or not body_lines[i+1].strip())
            if pb and nb:
                end_body_idx = i
                break

    # Monolithic narrative poem check
    if title_norm in MONOLITHIC_TITLES or (book_meta.get('source_type') == 'book_length_poem_or_sequence' and title_norm in MONOLITHIC_TITLES):
        s_line = start_body_idx + 1
        e_line = end_body_idx
        while s_line <= e_line and not body_lines[s_line - 1].strip():
            s_line += 1
        while e_line >= s_line and not body_lines[e_line - 1].strip():
            e_line -= 1
        if e_line - s_line >= 5:
            return [(s_line, e_line, book_meta.get('title', 'Untitled'))]

    # Special case: Stephen Crane (pg9870) War Is Kind - 27 untitled lyrics + Intrigue sequence
    if pg_id == '9870':
        delims = [start_body_idx]
        for idx in range(start_body_idx + 1, min(end_body_idx, len(body_lines))):
            line_idx = body_lines[idx].strip()
            if line_idx == 'INTRIGUE':
                delims.append(idx)
                break
            if idx >= 3 and not body_lines[idx-1].strip() and not body_lines[idx-2].strip() and not body_lines[idx-3].strip() and line_idx:
                delims.append(idx)
        results = []
        for k in range(len(delims)):
            p_start = delims[k] + 1
            p_end = delims[k+1] if k + 1 < len(delims) else end_body_idx
            while p_start <= p_end and not body_lines[p_start - 1].strip():
                p_start += 1
            while p_end >= p_start and not body_lines[p_end - 1].strip():
                p_end -= 1
            if k == 0:
                title = 'War Is Kind'
            elif k == len(delims) - 1:
                title = 'Intrigue'
            else:
                raw_t = body_lines[delims[k]].strip().strip('"“\'‘')
                title = re.sub(r'[,:;\.\-\—]+$', '', raw_t)
            results.append((p_start, p_end, title))
        return results

    # Special case: Christina Rossetti (pg76703) Sing-Song: A Nursery Rhyme Book - 126 nursery rhymes indexed in TOC
    if pg_id == '76703':
        toc = [body_lines[j].strip() for j in range(24, 278) if body_lines[j].strip() and body_lines[j].strip() != 'CONTENTS']
        def norm_lyric(s):
            s = s.replace('’', "'").replace('‘', "'")
            s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii').lower()
            s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
            s = s.replace('jives', 'lives')
            s = re.sub(r'\b1\b', 'one', s)
            s = re.sub(r'\b2\b', 'two', s)
            s = re.sub(r'bright eye[ds]', 'bright', s)
            s = re.sub(r'\bcrying my little on\b', 'crying my little one', s)
            return s
        matched = []
        for item in toc:
            n_item = norm_lyric(item)
            for idx in range(278, len(body_lines)):
                bl = body_lines[idx].strip()
                if not bl:
                    continue
                n_bl = norm_lyric(bl)
                if n_bl.startswith(n_item) or n_item.startswith(n_bl):
                    if idx == 0 or not body_lines[idx - 1].strip():
                        matched.append((idx + 1, item))
                        break
        matched.sort(key=lambda x: x[0])
        results = []
        for k, (pos, title) in enumerate(matched):
            p_start = pos
            p_end = matched[k+1][0] - 1 if k + 1 < len(matched) else end_body_idx
            while p_start <= p_end and not body_lines[p_start - 1].strip():
                p_start += 1
            while p_end >= p_start and not body_lines[p_end - 1].strip():
                p_end -= 1
            results.append((p_start, p_end, title))
        return results

    # Heading-based segmentation
    headings = []
    i = start_body_idx
    while i < end_body_idx:
        raw_s = body_lines[i]
        s = raw_s.strip()
        if not s:
            i += 1
            continue

        c = clean_heading_text(s).upper()
        prev_b = (i == 0 or not body_lines[i-1].strip() or bool(ROMAN_RE.match(clean_heading_text(body_lines[i-1]))))

        # Printed years and dates beneath titles are subtitles, not poem titles.
        if is_date_or_editorial_subtitle(s):
            i += 1
            continue

        # Skip a dedication block rather than joining its centered lines to
        # the first poem heading that follows it.
        if re.fullmatch(r'(?:DEDICATED|DEDICATION)', c):
            while i < end_body_idx and body_lines[i].strip():
                i += 1
            continue
        # A title-only run such as "109. The Daisy / 110. The Wallflower"
        # is a contents list when another numbered entry immediately follows.
        if _numbered_heading_is_contents_entry(body_lines, i, end_body_idx):
            i += 1
            continue
        # Repeated book titles inside the text are section dividers.
        if title_norm and len(c) >= 10 and title_norm.startswith(c.casefold()):
            i += 1
            continue

        # Special case: Edward Lear (pg13646) limericks preceded by [Illustration]
        if pg_id == '13646' and re.search(r'\[Illustration\]', s, re.I):
            v_start = i + 1
            while v_start < end_body_idx and not body_lines[v_start].strip():
                v_start += 1
            if v_start < end_body_idx:
                first_verse = body_lines[v_start].strip().strip('"“\'‘')
                if first_verse and is_verse_line(first_verse):
                    headings.append((v_start, first_verse))
                    i = v_start + 1
                    continue

        # Special case: William Ernest Henley (pg1568) Roman-numeral numbered poems
        if pg_id == '1568' and prev_b and re.match(r'^[IVXLCDM]+$', c):
            nxt = i + 1
            while nxt < end_body_idx and not body_lines[nxt].strip():
                nxt += 1
            if nxt < end_body_idx:
                nxt_raw = body_lines[nxt].strip()
                if re.match(r'^(_To_|\bI\.\s*M\.)', nxt_raw):
                    nxt2 = nxt + 1
                    while nxt2 < end_body_idx and not body_lines[nxt2].strip():
                        nxt2 += 1
                    if nxt2 < end_body_idx:
                        nxt_raw = body_lines[nxt2].strip()
                clean_t = re.sub(r'^[_\*# \t\"\'“”‘’]+|[_\*# \t\"\'“”‘’.:;,!?°—–-]+$', '', nxt_raw).strip()
                title_words = clean_t.split()[:5]
                if title_words:
                    henley_title = ' '.join(title_words).title()
                    v_chk = skip_prose_or_blank(nxt + 1, body_lines, end_body_idx)
                    verses = [body_lines[k].strip() for k in range(v_chk, min(end_body_idx, v_chk + 6)) if body_lines[k].strip()]
                    if len(verses) >= 2:
                        headings.append((i, henley_title))
                        i = nxt
                        continue

        # Special case: James Joyce (pg2817) Chamber Music Roman-numeral numbered lyrics (I to XXXVI)
        if pg_id == '2817' and prev_b and re.match(r'^[IVXLCDM]+$', c):
            nxt = i + 1
            while nxt < end_body_idx and not body_lines[nxt].strip():
                nxt += 1
            if nxt < end_body_idx:
                first_verse = body_lines[nxt].strip().strip('"“\'‘')
                clean_first = re.sub(r'^[_\*# \t\"\'“”‘’]+|[_\*# \t\"\'“”‘’.:;,!?°—–-]+$', '', first_verse).strip()
                title_words = clean_first.split()[:7]
                first_sub = ' '.join(title_words)
                joyce_title = f"Chamber Music {c}: {first_sub}"
                headings.append((i, joyce_title))
                i = nxt
                continue

        # Skip standalone bracketed markers (illustrations, notes, stage
        # directions), while retaining printed poem titles with bracketed
        # subtitles or editorial date qualifiers.
        if re.fullmatch(r'\[[^\]]+\]', s):
            i += 1
            continue

        # Capitalized verse lines at stanza starts can look like poem titles
        # (e.g. "The Sea of Faith" in Dover Beach). Real standalone headings
        # in these editions are separated from their body by a blank line;
        # when verse continues immediately, keep the line inside its poem.
        if (prev_b and i + 1 < end_body_idx and body_lines[i + 1].strip()
                and (is_verse_line(s) or len(c.split()) <= 2)
                and is_verse_line(body_lines[i + 1].strip())):
            i += 1
            continue

        # Skip theatrical stage directions and scene labels
        if re.search(r'\b(?:exit|exeunt)\b', s, re.I) or re.match(r'^(?:scene|act)\b', s, re.I):
            i += 1
            continue

        # Skip dramatic dialogue prefixes if dialogue follows on same line (e.g. _Raim._ Traitor!--Guido, ALICE. Good day)
        if re.match(r'^[_\s]*_[A-Za-z]+[_\.]+\s+(?:--|—|[A-Z])', s):
            i += 1
            continue
        if re.match(r'^[A-Z][a-z]+\._\s+[A-Z]', s):
            i += 1
            continue
        if ':' in s and re.match(r'^(?!FRAGMENT\b)(?:[A-Z\s]{2,20})\s*:\s*[A-Z]', s):
            after_col = s.split(':', 1)[1].strip()
            if (after_col.endswith(('.', '!', '?')) or len(after_col.split()) >= 4) and not re.search(r'\b(18\d\d|19\d\d|20\d\d|CANTO|SONNET|BALLAD|ODE|PART|BOOK)\b', after_col):
                i += 1
                continue
        if s.endswith(':') and len(s.split()) <= 2 and not any(w in s.upper() for w in ('DEACON', 'TALE', 'STORY', 'SONNET', 'PART', 'BOOK', 'CANTO')):
            i += 1
            continue

        if pg_id == '70543' and c in {'COLOR', 'EPITAPHS', "FOR LOVE'S SAKE", 'FOR LOVE’S SAKE', 'VARIA'}:
            i += 1
            continue
        is_standalone_article = c in {'THE', 'A', 'AN', 'OF', 'IN', 'ON', 'AND', 'TO', 'BY', 'FOR', 'FROM', 'WITH'}
        if prev_b and c and (is_standalone_article or not is_discard_heading(c)) and not ROMAN_RE.match(c):
            numbered_sonnet = bool(re.fullmatch(r'SONNET\s+[IVXLCDM0-9]+', c))
            if numbered_sonnet or not re.match(r'^(?:SONNET|POEM|CANTO|PART|STANZA|BOOK|ACT|SCENE)\s+[IVXLCDM0-9]+$', c):
                if is_heading_style(raw_s):
                    step = 1
                    raw_heading_parts = [clean_heading_text(s)]
                    curr_idx = i
                    while True:
                        nxt = curr_idx + 1
                        while nxt < end_body_idx and not body_lines[nxt].strip():
                            nxt += 1
                        if nxt >= end_body_idx:
                            break
                        raw_nxt = body_lines[nxt]
                        s_nxt = raw_nxt.strip()
                        c_nxt = clean_heading_text(s_nxt).upper()
                        # A short all-caps line immediately before dialogue is
                        # a speaker cue, not a continuation of the poem title.
                        if (c_nxt.isupper() and len(c_nxt.split()) <= 3
                                and nxt + 1 < end_body_idx and body_lines[nxt + 1].strip()
                                and is_verse_line(body_lines[nxt + 1].strip())):
                            break
                        if is_heading_style(raw_nxt) and not ROMAN_RE.match(c_nxt) and not is_discard_heading(c_nxt):
                            v_chk = skip_prose_or_blank(nxt + 1, body_lines, end_body_idx)
                            verses = [body_lines[k].strip() for k in range(v_chk, min(end_body_idx, v_chk + 8)) if body_lines[k].strip()]
                            if any(is_verse_line(v) for v in verses) or (v_chk < end_body_idx and is_heading_style(body_lines[v_chk])):
                                step = nxt - i + 1
                                raw_heading_parts.append(clean_heading_text(s_nxt))
                                curr_idx = nxt
                                continue
                        break

                    title_name = " ".join(raw_heading_parts).strip()
                    c_title = clean_heading_text(title_name).upper()
                    if is_discard_heading(c_title) or c_title in {'THE', 'A', 'AN', 'OF', 'IN', 'ON', 'AND', 'TO', 'BY', 'FOR', 'FROM', 'WITH'}:
                        i += 1
                        continue

                    v_start = skip_prose_or_blank(i + step, body_lines, end_body_idx)
                    verses = [body_lines[k].strip() for k in range(v_start, min(end_body_idx, v_start + 8)) if body_lines[k].strip()]
                    if len(verses) >= 3 and sum(1 for v in verses if is_verse_line(v)) >= 2:
                        headings.append((i, title_name))
                        i = v_start
                        continue
        i += 1

    # Inject embedded long poems
    numbered_sequence = numbered_poem_sequence_headings(body_lines, start_body_idx, end_body_idx)
    existing_sequence_titles = bool(
        numbered_sequence
        and len(headings) == len(numbered_sequence)
        and [position for position, _ in headings] == [position for position, _ in numbered_sequence]
        and all(title != str(number) for (_, title), (_, number) in zip(headings, numbered_sequence))
    )
    if numbered_sequence and not existing_sequence_titles:
        headings = numbered_sequence

    if pg_id in EMBEDDED_LONG_POEMS:
        for el_start, el_end, el_title in EMBEDDED_LONG_POEMS[pg_id]:
            # ``el_start``/``el_end`` are one-indexed source lines; heading
            # positions are zero-indexed line offsets.
            headings = [h for h in headings if not (el_start - 1 <= h[0] < el_end)]
            headings.append((el_start - 1, el_title))
        headings.sort(key=lambda x: x[0])

    if len(headings) >= 2:
        results = []
        for k, (pos, raw_t) in enumerate(headings):
            p_start = pos + 1
            p_end = headings[k+1][0] if k + 1 < len(headings) else end_body_idx
            # Truncate before any trailing transcriber notes, table boxes, or editorial variant apparatus
            for j in range(p_start - 1, min(p_end, len(body_lines))):
                line_j = body_lines[j].strip()
                if re.match(r"^TRANSCRIBER(?:’S|'S)?\s+NOTES?", line_j, re.I) or line_j.startswith("+---"):
                    p_end = j
                    break
                # Truncate before trailing NOTES: / TEXTUAL NOTES: / line variant apparatus
                if line_j.upper() in ('NOTES:', 'NOTE:', 'TEXTUAL NOTES:', 'NOTES ON THE TEXT:', "EDITOR'S NOTES:", 'EDITORS NOTES:'):
                    p_end = j
                    break
                if clean_heading_text(line_j).upper() in ('CONTENTS', 'TABLE OF CONTENTS'):
                    p_end = j
                    break
                if re.match(r'^(?:\[\d+\]|\(\d+\)|\[Footnote\s+\d+:?)\s*', line_j, re.I):
                    # Detached numbered notes belong to the edition apparatus.
                    p_end = j
                    break
                if (re.fullmatch(r'\[(?:illustration|frontispiece)(?::[^\]]*)?\]', line_j, re.I)
                        and all(not x.strip() or re.fullmatch(r'\[(?:illustration|frontispiece)(?::[^\]]*)?\]', x.strip(), re.I)
                                for x in body_lines[j + 1:p_end])):
                    p_end = j
                    break
            while p_start <= p_end and not body_lines[p_start - 1].strip():
                p_start += 1
            while p_end >= p_start and not body_lines[p_end - 1].strip():
                p_end -= 1
            # Printed explanatory footnotes are often placed between numbered
            # poems. Keep a terminal verse line carrying a marker, but do not
            # append the detached note body to the preceding poem.
            if (p_end >= p_start + 1
                    and re.match(r'^(?:\(\d+\)|\[\d+\])\s+\S', body_lines[p_end - 1].strip())
                    and not body_lines[p_end - 2].strip()):
                p_end -= 1
                while p_end >= p_start and not body_lines[p_end - 1].strip():
                    p_end -= 1
            # A standalone Roman numeral immediately before a detected title
            # introduces that next numbered poem; it does not belong to the
            # previous poem's final line span.
            if k + 1 < len(headings) and p_end >= p_start and ROMAN_RE.fullmatch(clean_heading_text(body_lines[p_end - 1]).upper()):
                p_end -= 1
                while p_end >= p_start and not body_lines[p_end - 1].strip():
                    p_end -= 1
            while (k + 1 < len(headings) and p_end >= p_start
                   and is_heading_style(body_lines[p_end - 1])
                   and (is_discard_heading(clean_heading_text(body_lines[p_end - 1]))
                        or (pg_id == '70543' and clean_heading_text(body_lines[p_end - 1]).upper() in {'COLOR', 'EPITAPHS', "FOR LOVE'S SAKE", 'FOR LOVE’S SAKE', 'VARIA'}))):
                p_end -= 1
                while p_end >= p_start and not body_lines[p_end - 1].strip():
                    p_end -= 1
            non_empty_lines = [body_lines[j].strip() for j in range(p_start - 1, p_end) if body_lines[j].strip()]
            verse_lines = [l for l in non_empty_lines if is_verse_line(l)]
            if len(verse_lines) < 3 or len(" ".join(non_empty_lines).split()) < 15:
                continue

            # Reject dramatic dialogue speech turns and theatrical stage directions
            speaker_colons = sum(1 for line in non_empty_lines if re.match(r'^[A-Z][A-Z\s\.\-]{1,25}:', line))
            stage_dirs = sum(1 for line in non_empty_lines if re.search(r'\[(?:Enter|Exit|Exeunt|Aside|Re-enter|To\s+[A-Z]+)[^\]]*\]', line, re.I) or re.search(r'_(?:Enter|Exit|Exeunt|Pupils|The pupils)[^_]*_', line, re.I))
            if speaker_colons >= 2 or stage_dirs >= 2 or (speaker_colons >= 1 and stage_dirs >= 1):
                continue

            clean_t = raw_t.title() if (raw_t.isupper() or any(w.isupper() for w in raw_t.split())) and len(raw_t.split()) <= 8 else raw_t
            clean_t = re.sub(r"(['’])S\b", r"\1s", clean_t)
            if pg_id == '20504' and p_start == 5453:
                # This memorial poem has a short biographical notice before
                # the verse; start the extracted text at the poem itself.
                p_start = 5461
            results.append((p_start, p_end, clean_t))

        filtered_results = []
        for p_start, p_end, clean_t in results:
            t_clean_lower = clean_t.strip().lower()
            if t_clean_lower in (
                'percy b. shelley', 'introductory note', 'scituate, june, 1895',
                'gerard m. hopkins july 24, 1866', 'preface to the cenci', 'note (1845)',
                'pisa, june 22, 1821', 'pisa, june 22, 1821.', 'pisa, november 1, 1821', 'pisa, november 1, 1821.',
                'frederick a. stokes company', 'printed at the complete press', 'the complete press',
                'prose', 'some books by amy lowell', 'some books', 'cabinet editions of the poets',
                'critical extracts from reviews', 'critical extracts from reviews.',
                'selections from poems by acton bell',
                'tales and historic scenes', 'tales and historic scenes.', 'tales and historic scenes: second series',
                'second series', 'second series.', 'first series', 'first series.',
                'charlotte porter', 'helen a. clarke', 'charlotte porter helen a. clarke', 'charlotte porter and helen a. clarke'
            ):
                continue
            if re.match(r'^(?:part|book|section|canto)\s+(?:one|two|three|four|five|six|first|second|third|fourth|fifth|sixth|[ivxlcdm]+|\d+)\.?$', t_clean_lower):
                continue
            if re.match(r'^(?:first|second|third|fourth)\s+series\.?$', t_clean_lower):
                continue
            if re.match(r'^(?:critical\s+extracts|tales\s+and\s+historic\s+scenes)\b', t_clean_lower):
                continue
            if re.match(r'^(?:charlotte\s+porter|helen\s+a\.?\s+clarke)\b', t_clean_lower):
                continue
            if re.search(r'\b(?:note|notes|preface|advertisement|postscript|introduction|dedication|epilogue|prologue)\s*(?:\(\d+\)|\d+)?$', t_clean_lower):
                continue
            if re.search(r'^(?:[‘\'"]?\s*(?:pisa|rome|florence|fiesole|london|paris|cambridge|oxford|scituate|edinburgh|geneva|naples)[,\s]+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d))', t_clean_lower):
                continue
            if any(t_clean_lower.startswith(prefix) for prefix in ('annotation', 'critical annotation', 'annotations on')):
                continue
            # Dramatic speaker names or stage directions in titles
            if re.search(r'\b(enter|exit|exeunt|pupil|boar|dramatis|personae|personæ|act\s+[ivxlcdm\d]+|scene\s+[ivxlcdm\d]+|iona\s+taurina|purganax|swellfoot|wise\s+man)\b', t_clean_lower):
                continue
            # Publisher paratext
            span_lines = body_lines[p_start - 1:p_end]
            if _is_contents_listing_span(span_lines) or _is_unmistakable_paratext(clean_t, span_lines):
                continue
            span_text = " ".join([body_lines[j].strip() for j in range(p_start - 1, p_end) if body_lines[j].strip()])
            if re.search(r'\b(?:printed\s+(?:in\s+england\s+at|at\s+the\s+complete\s+press|by\s+chatto\s+&\s+windus)|frederick\s+a\.\s+stokes)\b', span_text, re.I):
                continue
            if re.search(r'\b(?:transcriber\’?s\s+note|see\s+facsimile)\b', span_text, re.I):
                continue

            if pg_id == '70543' and t_clean_lower == 'color':
                continue

            if pg_id == '8639':
                # Southey's prose legend precedes the verse poem of the same
                # title; the source citation otherwise contaminates its title.
                if p_start == 1378:
                    continue
                if p_start == 1395:
                    clean_t = 'The Rose'

            # Wilde's prefatory prose essay is headed by a bibliographical
            # note and L'Envoi; it is not a poem in Rose Leaf and Apple Leaf.
            if pg_id == '35903' and p_start == 62:
                continue

            if pg_id == '8187' and p_start in {10645, 45241}:
                # Dedication/preface matter for Poems Relating to America and
                # the later Corruption and Intolerance section precede the
                # actual verse spans and were mistaken for short-line poetry.
                continue

            if pg_id == '13586' and p_start in {3053, 3136}:
                # A preface fragment and prose argument for The Voyage of Columbus.
                continue

            if pg_id == '304' and p_start == 3628 and p_end == 3677:
                # The 1909 advertisement-source note follows the final stanza.
                p_end = 3672

            if pg_id == '55032' and p_start == 166:
                # A prose declaration of faith precedes the poems in this book.
                continue

            if pg_id == '55032' and p_start in {336, 357}:
                # Quotations cited as evidence in the preceding prose essay.
                continue
            if pg_id == '55032' and p_start == 368:
                # The closing Galileo quotation and section heading precede
                # the first actual poem, The Chemistry of Character.
                p_start = 380
                clean_t = 'The Chemistry of Character'

            if pg_id == '4800':
                if 'revolt of islam' in t_clean_lower and p_end <= 2765:
                    continue
                # Exclude Shelley verse dramas: Prometheus Unbound, The Cenci, Swellfoot, Hellas, Charles I, Tasso, Magico Prodigioso, Faust
                if (11690 <= p_start <= 15890) or (15890 <= p_start <= 20130) or (23590 <= p_start <= 25150) or (26780 <= p_start <= 29313) or (29314 <= p_start <= 30400) or (34410 <= p_start <= 34510) or (46140 <= p_start <= 47350) or (47351 <= p_start <= 48230):
                    continue
                if p_start >= 56637:
                    continue
            if pg_id == '66785':
                # Exclude Felicia Hemans prose reviews, collection headings, and verse dramas
                if (13269 <= p_start <= 13407) or (22155 <= p_start <= 22171):
                    continue
                if (17639 <= p_start <= 21843) or (29360 <= p_start <= 30105) or (30064 <= p_start <= 33831) or (34475 <= p_start <= 36500):
                    continue
                if p_start >= 71720:
                    continue
            if pg_id == '22403':
                # Exclude Hopkins dramatic fragment St. Winefred's Well
                if 2535 <= p_start <= 2743:
                    continue
            if pg_id == '30652' and t_clean_lower == 'in the seven woods' and p_end < 76:
                continue
            if pg_id == '36865' and p_start >= 1930:
                continue
            filtered_results.append((p_start, p_end, clean_t))

        if len(filtered_results) >= 2:
            return filtered_results

    # Fallback single poem for the whole volume
    s_line = start_body_idx + 1
    e_line = end_body_idx
    while s_line <= e_line and not body_lines[s_line - 1].strip():
        s_line += 1
    while e_line >= s_line and not body_lines[e_line - 1].strip():
        e_line -= 1
    if e_line - s_line >= 5:
        return [(s_line, e_line, book_meta.get('title', 'Untitled'))]

    return []

def parse_book_lines(body_lines, book_meta):
    from src.corpus.integrity import repair_segments
    return repair_segments(body_lines, str(book_meta.get('pg_id', '')),
                           _parse_book_lines(body_lines, book_meta))


def main():
    repo_root = Path(__file__).resolve().parents[1]
    manifest_path = repo_root / 'manifests/corpus_B_broad_150.csv'
    bodies_dir = repo_root / 'data/prepared/bodies'
    import argparse
    parser = argparse.ArgumentParser(description='Draft unverified source spans; never overwrites reviewed spans by default.')
    parser.add_argument('--outdir', type=Path, default=repo_root / 'data/drafts')
    args = parser.parse_args()
    parsed_cache_dir = args.outdir / 'parsed_cache'
    parsed_cache_dir.mkdir(parents=True, exist_ok=True)
    out_spans_path = args.outdir / 'poem_spans_draft.csv'

    with manifest_path.open(encoding='utf-8-sig', newline='') as f:
        manifest = list(csv.DictReader(f))

    span_rows = []
    total_poems = 0
    books_processed = 0

    fields = ['pg_id','start_line','end_line','poem_title','poet','author_id','country','composition_year',
              'sequence_id','source_type','boundary_verified','is_complete','genre','is_translation',
              'first_publication_year','date_verified','source_edition_year','date_confidence','date_evidence','reviewer','boundary_notes',
              'book_title','work_id','parent_unit_id','unit_type','poetic_form']

    for b_idx, book in enumerate(manifest, 1):
        pg_id = str(book['pg_id']).strip()
        body_file = bodies_dir / f"pg{pg_id}.txt"
        if not body_file.is_file():
            continue

        raw_body = body_file.read_text(encoding='utf-8')
        lines = raw_body.splitlines()
        segments = parse_book_lines(lines, book)
        if not segments:
            continue

        # Prefer actual_source_print_year if provided, fallback to first_year_listed
        source_year_raw = book.get('first_year_listed', '').strip()
        act_yr = str(book.get('actual_source_print_year', '')).strip()
        m_act = re.search(r'\b(1[789]\d\d|20\d\d)\b', act_yr)
        if m_act:
            source_edition_year = m_act.group(1)
        else:
            source_year_raw = book.get('first_year_listed', '').strip()
            m_src = re.search(r'\b(1[789]\d\d|20\d\d)\b', source_year_raw)
            source_edition_year = m_src.group(1) if m_src else '1900'
        country = book.get('country', 'England')
        source_type = book.get('source_type', 'poetry_collection')
        default_author = book.get('author', 'Unknown')
        book_title = book.get('title', '').strip()

        parsed_book_poems = []

        for p_idx, (start, end, title) in enumerate(segments, 1):
            t_clean_lower = title.strip().lower()
            if t_clean_lower in (
                'percy b. shelley', 'introductory note', 'scituate, june, 1895',
                'gerard m. hopkins july 24, 1866', 'preface to the cenci', 'note (1845)',
                'pisa, june 22, 1821', 'pisa, june 22, 1821.',
                'critical extracts from reviews', 'critical extracts from reviews.',
                'tales and historic scenes: second series', 'second series', 'second series.',
                'charlotte porter helen a. clarke', 'charlotte porter and helen a. clarke',
                'charlotte porter', 'helen a. clarke'
            ):
                continue
            if re.search(r'\b(?:note|notes|preface|advertisement|postscript|introduction|dedication|epilogue|prologue)\s*(?:\(\d+\)|\d+)?$', t_clean_lower):
                continue
            if re.search(r'^(?:[‘\'"]?\s*(?:pisa|rome|florence|london|paris|cambridge|oxford|scituate|edinburgh|geneva|naples)[,\s]+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d))', t_clean_lower):
                continue
            if pg_id == '70543' and t_clean_lower == 'color':
                continue

            if pg_id == '4800':
                # Exclude prose preface of Revolt of Islam
                if 'revolt of islam' in t_clean_lower and end <= 2765:
                    continue
                # Exclude verse dramas: Prometheus Unbound (11690-15890), The Cenci (15890-20130),
                # Hellas (26780-29313), Charles the First (29314-30400), Scenes from Faust of Goethe (47347-48230)
                if (11690 <= start <= 15890) or (15890 <= start <= 20130) or (26780 <= start <= 29313) or (29314 <= start <= 30400) or (47347 <= start <= 48230):
                    continue
                if start >= 56637:
                    continue
            if pg_id == '66785':
                # Exclude Felicia Hemans prose reviews, collection headings, and verse dramas:
                if (13269 <= start <= 13407) or (22155 <= start <= 22171):
                    continue
                if (17639 <= start <= 21625) or (30064 <= start <= 33831) or (34475 <= start <= 36500):
                    continue
                if start >= 71720:
                    continue
            if pg_id == '30652' and t_clean_lower == 'in the seven woods' and end < 76:
                continue
            # Author attribution and genre logic
            poet = default_author
            genre = 'poetry'
            unit_type = 'independent_poem'
            poetic_form = 'lyric'
            t_low = title.lower()

            if pg_id == '9622':  # Lyrical Ballads (Wordsworth & Coleridge)
                if t_low in COLERIDGE_LB_TITLES or any(w in t_low for w in ('ancyent', 'ancient mariner', 'foster-mother', 'nightingale', 'dungeon')):
                    poet = "Samuel Taylor Coleridge"
                else:
                    poet = "William Wordsworth"
                if 'foster-mother' in t_low or 'dramatic fragment' in t_low:
                    genre = 'dramatic_verse'
                    unit_type = 'dramatic_fragment'
                    poetic_form = 'dramatic_fragment'
            elif pg_id == '1019':  # Currer, Ellis, Acton Bell
                if start >= 2000 and start < 3500:
                    poet = "Emily Brontë"
                elif start >= 3500:
                    poet = "Anne Brontë"
                else:
                    poet = "Charlotte Brontë"
            elif pg_id in ('18238', '18007'):  # Songs from Vagabondia
                poet = "Bliss Carman"

            if pg_id == '2817':
                unit_type = 'sequence_member'
            elif pg_id in ('70266', '841', '25153', '15652') and any(w in t_low for w in ('golfre', 'lascar', 'cremona violin', 'king olaf', 'precious leg')):
                unit_type = 'narrative_work'

            from src.corpus.integrity import load_rules
            checked = next((w for w in load_rules().get(pg_id,{}).get('works',[]) if w['start']==start and w['end']==end),{})
            from src.corpus.source_profiles import load_profiles
            proposed = next((w for w in load_profiles().get(pg_id,{}).get('proposed_works',[]) if w['start']==start and w['end']==end),{})
            unit_type = checked.get('unit_type',proposed.get('unit_type',unit_type))
            author_id = norm_author_id(poet)
            p_text = "\n".join(lines[start-1:end]).strip()

            # Granular poem-level first publication date resolution
            first_pub_year, date_conf, date_ev = resolve_poem_date(
                poet=poet,
                title=title,
                pg_id=pg_id,
                source_edition_year=source_edition_year,
                manifest_first_year=source_year_raw,
                poem_text=p_text
            )

            span_rows.append({
                'pg_id': pg_id,
                'start_line': start,
                'end_line': end,
                'poem_title': title,
                'poet': poet,
                'author_id': author_id,
                'country': country,
                'composition_year': '',
                'sequence_id': f"seq_{pg_id}" if len(segments) > 1 else '',
                'source_type': source_type,
                'boundary_verified': 'false',
                'is_complete': 'false',
                'genre': genre,
                'is_translation': 'false',
                'first_publication_year': first_pub_year,
                'date_verified': 'false',
                'source_edition_year': source_edition_year,
                'date_confidence': date_conf,
                'date_evidence': date_ev,
                'reviewer': '',
                'boundary_notes': 'machine_proposal_requires_source_review',
                'book_title': book_title,
                'work_id': f"work_{pg_id}_{p_idx:04d}",
                'parent_unit_id': f"seq_{pg_id}" if len(segments) > 1 else '',
                'unit_type': unit_type,
                'poetic_form': poetic_form
            })

            parsed_book_poems.append({
                'poem_index': p_idx,
                'poem_name': title,
                'author': poet,
                'year': int(first_pub_year) if first_pub_year else None,
                'country': country,
                'start_line': start,
                'end_line': end,
                'line_count': len([l for l in lines[start-1:end] if l.strip()]),
                'date_confidence': date_conf,
                'date_evidence': date_ev,
                'full_text': p_text
            })

        cache_data = {
            'pg_id': int(pg_id),
            'title': book.get('title', ''),
            'author': default_author,
            'year': int(source_edition_year),
            'country': country,
            'source_type': source_type,
            'poem_count': len(parsed_book_poems),
            'poems': parsed_book_poems
        }
        (parsed_cache_dir / f"pg{pg_id}_parsed.json").write_text(json.dumps(cache_data, indent=2, ensure_ascii=False), encoding='utf-8')

        total_poems += len(segments)
        books_processed += 1

    with out_spans_path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(span_rows)

    print(f"Parsed {books_processed} books into {len(span_rows)} UNVERIFIED poem proposals.")
    print(f"Saved spans to {out_spans_path} and parsed JSON to {parsed_cache_dir}")

if __name__ == '__main__':
    main()
