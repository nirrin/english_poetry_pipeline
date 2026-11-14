"""Topic registry and loader for discovered granular topics.

Loads the 59 discovered topics produced by scripts/11_discover_granular_topics.py
from data/topics/discovered_60_topics.csv.
"""

from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

DEFAULT_TOPICS_FILE = Path("data/topics/discovered_60_topics.csv")


def load_discovered_topics(
    topics_path: Optional[Path | str] = None,
) -> Dict[str, Any]:
    """Load the discovered topic list and metadata.

    Args:
        topics_path: Path to discovered_60_topics.csv.

    Returns:
        Dict with:
            - 'topic_titles': List[str] of single-word scholarly topic titles
            - 'topic_ids': Dict[str, int] mapping title to topic_id
            - 'topic_keywords': Dict[str, List[str]] mapping title to top keywords
            - 'df': pd.DataFrame with full metadata
    """
    if topics_path is None:
        # Search relative to workspace root
        for candidate in [
            DEFAULT_TOPICS_FILE,
            Path(__file__).resolve().parent.parent / "data/topics/discovered_60_topics.csv",
        ]:
            if candidate.exists():
                topics_path = candidate
                break

    if topics_path is None or not Path(topics_path).exists():
        raise FileNotFoundError(f"Discovered topics file not found at {topics_path}. Ensure scripts/11_discover_granular_topics.py has been run.")

    df = pd.read_csv(topics_path)
    titles = df["topic_title"].tolist()
    id_map = dict(zip(df["topic_title"], df["topic_id"]))

    kw_map = {}
    for _, row in df.iterrows():
        kw_raw = str(row.get("top_keywords", ""))
        kw_list = [k.strip() for k in kw_raw.split(",") if k.strip()]
        kw_map[row["topic_title"]] = kw_list

    return {
        "topic_titles": titles,
        "topic_ids": id_map,
        "topic_keywords": kw_map,
        "df": df,
    }


def get_discovered_topic_titles(topics_path: Optional[Path | str] = None) -> List[str]:
    """Convenience helper returning just the list of 59 discovered topic titles."""
    data = load_discovered_topics(topics_path)
    return data["topic_titles"]
