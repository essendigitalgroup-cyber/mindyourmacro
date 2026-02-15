from typing import TypedDict, List, Optional

class ArticleState(TypedDict):
    """
    Standardized State Schema for Article Generation Pipeline.
    Mimics LangGraph StateGraph pattern.
    """
    topic: str
    brief_id: str
    sections: List[dict]  # List of {title: str, content: str}
    topics_covered: List[str]  # The Scaffold Ledger
    canonical_facts: str  # The Single Source of Truth string
    errors: List[str]
    metadata: dict  # intent, voice, etc.
