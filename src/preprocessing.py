"""Phase 3: Dual-Track Preprocessing (Jina-v3 Embeddings vs. c-TF-IDF).

Dual-Track Architecture:
- Track A (For Dense Transformer Embeddings, e.g. Jina-v3):
  Preserves all grammatical particles, negation, syntax, and natural sentence
  flow. Normalizes poetic contractions and archaic elisions (o'er -> over,
  'tis -> it is, upturn'd -> upturned) using regex boundaries.
- Track B (For c-TF-IDF / BERTopic CountVectorizer):
  Applies POS-aware spaCy lemmatization restricted to content parts of speech
  (NOUN, ADJ, VERB), eliminates archaic function words and Gutenberg paratext,
  filters 'art' only when auxiliary/verb, and logs authentic surface forms
  (lemma_to_surface) for presentation grounding.
"""

from __future__ import annotations

import logging
import re
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Set, Tuple

from sklearn.feature_extraction.text import CountVectorizer

logger = logging.getLogger(__name__)

# Explicit poetic elision and orthographic normalization dictionary
ELISION_MAP: Dict[str, str] = {
    "o'er": "over",
    "e'er": "ever",
    "ne'er": "never",
    "e'en": "even",
    "thro'": "through",
    "thro": "through",
    "tho'": "though",
    "'neath": "beneath",
    "'mid": "amid",
    "'midst": "amid",
    "'gainst": "against",
    "'mong": "among",
    "'mongst": "among",
    "'twixt": "between",
    "'round": "around",
    "'tis": "it is",
    "'twas": "it was",
    "'twere": "it were",
    "'twill": "it will",
    "th'": "the",
    "o'": "of",
    "i'": "in",
    "heav'n": "heaven",
    "heav'ns": "heavens",
    "flow'r": "flower",
    "flow'rs": "flowers",
    "pow'r": "power",
    "pow'rs": "powers",
    "tow'r": "tower",
    "tow'rs": "towers",
    "ev'ry": "every",
    "mem'ry": "memory",
    "spir't": "spirit",
    "shew": "show",
    "shewed": "showed",
    "shewn": "shown",
}

ARCHAIC_STOPWORDS: Set[str] = {
    "thou", "thee", "thy", "thine", "ye", "doth", "dost", "hath", "hast",
    "shalt", "wilt", "wouldst", "shouldst", "couldst", "mightst", "canst",
    "didst", "hadst", "wast", "wert", "ere", "unto", "whence", "wherefore",
    "hither", "thither", "whither", "thence", "hence", "methinks", "mayst",
    "nay", "yea", "alas", "lo", "o", "oh", "ah", "huh", "whilst", "amongst",
    "betwixt", "aught", "naught", "nought", "aint", "yer", "dont", "hes",
    "hed", "ive", "thats", "ill", "upturnd", "lifes", "ladys",
}

PARATEXT_STOPWORDS: Set[str] = {
    "canto", "stanza", "book", "part", "page", "footnote", "illustration",
    "chapter", "verse", "line", "poem", "sonnet", "section", "volume",
    "gutenberg", "ebook", "project", "author", "edition", "published",
    "posthumous", "preface", "notes", "printed", "translation",
}

ELISION_RE = re.compile(
    r"(?<!\w)(" + "|".join(re.escape(k) for k in sorted(ELISION_MAP, key=len, reverse=True)) + r")(?!\w)",
    flags=re.IGNORECASE,
)
PAST_ELISION_RE = re.compile(r"(?<!\w)([a-zA-Z]{2,})'d(?!\w)", flags=re.IGNORECASE)
ROMAN_NUMERAL_RE = re.compile(
    r"^(?=[mdclxvi]+$)m{0,4}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$"
)

_NLP_MODEL = None


def get_spacy_model():
    """Lazily load spacy en_core_web_sm model with fast disabled components."""
    global _NLP_MODEL
    if _NLP_MODEL is None:
        import spacy
        _NLP_MODEL = spacy.load("en_core_web_sm", disable=["parser", "ner"])
    return _NLP_MODEL


def _expand_past_elision(match: re.Match) -> str:
    """Expand archaic contracted past tenses (e.g. burn'd -> burned, upturn'd -> upturned)."""
    stem = match.group(1).lower()
    nlp = get_spacy_model()
    known = nlp.vocab.strings
    if f"{stem}ed" in known:
        return f"{stem}ed"
    if f"{stem}d" in known:
        return f"{stem}d"
    return f"{stem}ed"


def track_a_normalize_for_jina(text: str) -> str:
    """Track A: Light normalization for dense transformer embeddings.

    Preserves full punctuation, grammatical syntax, and negation words while
    expanding archaic elisions and normalizing smart quotes/dashes.
    """
    if not text:
        return ""
    s = str(text)
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")
    s = s.replace("—", " ").replace("–", " ").replace("―", " ")
    s = ELISION_RE.sub(lambda m: ELISION_MAP[m.group(0).lower()], s)
    s = PAST_ELISION_RE.sub(_expand_past_elision, s)
    return re.sub(r"\s+", " ", s).strip()


def track_b_lemmatize_for_ctfidf(
    texts: List[str],
    allowed_pos: Optional[Set[str]] = None,
    min_word_len: int = 3,
    batch_size: int = 256,
) -> Tuple[List[str], Dict[str, Counter]]:
    """Track B: Batched POS-aware spaCy lemmatization for c-TF-IDF representation.

    Args:
        texts: Input texts (pre-processed via Track A).
        allowed_pos: Set of allowed POS tags. Default: {"NOUN", "ADJ", "VERB"}.
        min_word_len: Minimum character length for valid lemmas.
        batch_size: spaCy pipeline batch size.

    Returns:
        A tuple of (lemmatized_documents, lemma_to_surface_counts).
    """
    if allowed_pos is None:
        allowed_pos = {"NOUN", "ADJ", "VERB"}

    nlp = get_spacy_model()
    spacy_stopwords = nlp.Defaults.stop_words
    all_stopwords = spacy_stopwords | ARCHAIC_STOPWORDS | PARATEXT_STOPWORDS

    lemma_docs: List[str] = []
    lemma_to_surface: Dict[str, Counter] = defaultdict(Counter)

    for doc in nlp.pipe(texts, batch_size=batch_size):
        tokens: List[str] = []
        for tok in doc:
            if not tok.is_alpha:
                continue
            pos = tok.pos_
            if pos not in allowed_pos:
                continue

            raw_lower = tok.text.lower()
            # Drop archaic auxiliary/verb 'art' (e.g. 'thou art') while keeping noun 'art'
            if raw_lower == "art" and pos in {"AUX", "VERB"}:
                continue

            lemma = tok.lemma_.lower().strip()
            if (
                len(lemma) < min_word_len
                or lemma in all_stopwords
                or raw_lower in all_stopwords
                or ROMAN_NUMERAL_RE.match(lemma)
            ):
                continue

            tokens.append(lemma)
            lemma_to_surface[lemma][raw_lower] += 1

        lemma_docs.append(" ".join(tokens))

    return lemma_docs, dict(lemma_to_surface)


class CleanCountVectorizer(CountVectorizer):
    """CountVectorizer configured for Track B lemmatized documents in c-TF-IDF.

    In BERTopic, the vectorizer operates on topic-aggregated documents (one per topic).
    Therefore, min_df must be small (1 or 2) to ensure max_df >= min_df regardless
    of the number of discovered topics.
    """

    def __init__(
        self,
        min_df: int = 1,
        max_df: float = 0.95,
        ngram_range: Tuple[int, int] = (1, 2),
        token_pattern: str = r"(?u)\b[a-z]{3,}\b",
        **kwargs,
    ):
        super().__init__(
            min_df=min_df,
            max_df=max_df,
            ngram_range=ngram_range,
            token_pattern=token_pattern,
            **kwargs,
        )

    def build_analyzer(self):
        analyzer = super().build_analyzer()

        def clean_analyze(doc):
            tokens = analyzer(doc)
            # Remove duplicated unigram bigrams (e.g., 'song song', 'love love')
            return [
                t
                for t in tokens
                if len(t.split()) != 2 or t.split()[0] != t.split()[1]
            ]

        return clean_analyze


def build_clean_vectorizer(
    min_df: int = 1,
    max_df: float = 0.95,
    ngram_range: Tuple[int, int] = (1, 2),
) -> CleanCountVectorizer:
    """Convenience constructor for CleanCountVectorizer with standard hyperparameters."""
    return CleanCountVectorizer(
        min_df=min_df,
        max_df=max_df,
        ngram_range=ngram_range,
    )
