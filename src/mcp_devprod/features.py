"""Feature pipeline for the tool-routing classifier."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer

KEYWORDS = {
    "kw_pr":         re.compile(r"\b(pr|pull request|merge|commit|diff|branch)\b", re.I),
    "kw_issue":      re.compile(r"\b(issue|bug report|feature request)\b", re.I),
    "kw_repo":       re.compile(r"\brepo|repository\b", re.I),
    "kw_jira":       re.compile(r"\b(ticket|jira|epic|sprint|backlog|in progress|blocked)\b", re.I),
    "kw_conf":       re.compile(r"\b(page|wiki|confluence|adr|runbook|onboarding|space)\b", re.I),
    "kw_create":     re.compile(r"\b(open|create|new|file)\b", re.I),
    "kw_search":     re.compile(r"\b(find|search|show|list)\b", re.I),
}

JIRA_KEY_RX = re.compile(r"\b[A-Z]{2,5}-\d{1,5}\b")
ISSUE_HASH_RX = re.compile(r"#\d{2,5}\b")

HAND_FEATURE_COLS = list(KEYWORDS.keys()) + ["len", "has_jira_key", "has_issue_hash", "has_url"]


def hand_features(text: str) -> dict:
    out = {k: int(bool(rx.search(text))) for k, rx in KEYWORDS.items()}
    out["len"] = len(text)
    out["has_jira_key"] = int(bool(JIRA_KEY_RX.search(text)))
    out["has_issue_hash"] = int(bool(ISSUE_HASH_RX.search(text)))
    out["has_url"] = int("http" in text)
    return out


def hand_feature_frame(texts: list[str]) -> pd.DataFrame:
    return pd.DataFrame([hand_features(t) for t in texts], columns=HAND_FEATURE_COLS)


def build_tfidf() -> TfidfVectorizer:
    return TfidfVectorizer(
        min_df=2, max_features=2000, ngram_range=(1, 2), lowercase=True,
    )


def stack_features(hand: pd.DataFrame, tfidf: csr_matrix) -> csr_matrix:
    """Concatenate hand-crafted dense features with sparse TF-IDF."""
    dense = csr_matrix(hand.values.astype(float))
    return hstack([dense, tfidf]).tocsr()
