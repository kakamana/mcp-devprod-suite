"""Train + persist the tool-routing classifier."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    top_k_accuracy_score,
)

from .features import HAND_FEATURE_COLS, build_tfidf, hand_feature_frame, stack_features

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["github", "jira", "confluence", "ambiguous"]


def fit_router(texts: list[str], y: pd.Series, seed: int = 0):
    tfidf = build_tfidf()
    Xt = tfidf.fit_transform(texts)
    hand = hand_feature_frame(texts)
    X = stack_features(hand, Xt)
    lr = LogisticRegression(
        C=1.0,
        class_weight="balanced",
        max_iter=2000,
        multi_class="multinomial",
        random_state=seed,
    )
    lr.fit(X, y)
    return dict(tfidf=tfidf, lr=lr, classes=lr.classes_.tolist())


def predict(model: dict, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
    tfidf = model["tfidf"]
    lr = model["lr"]
    Xt = tfidf.transform(texts)
    hand = hand_feature_frame(texts)
    X = stack_features(hand, Xt)
    proba = lr.predict_proba(X)
    pred = lr.predict(X)
    return pred, proba


def evaluate_router(model: dict, texts: list[str], y_true: pd.Series) -> dict:
    pred, proba = predict(model, texts)
    classes = model["classes"]
    return dict(
        accuracy=float(accuracy_score(y_true, pred)),
        top2=float(top_k_accuracy_score(y_true, proba, k=2, labels=classes)),
        macro_f1=float(f1_score(y_true, pred, average="macro")),
        report=classification_report(y_true, pred, output_dict=True, zero_division=0),
        confusion=confusion_matrix(y_true, pred, labels=classes).tolist(),
        classes=classes,
    )


def save(model: dict, name: str = "router_lr.pkl") -> Path:
    path = MODEL_DIR / name
    joblib.dump(model, path)
    return path


def load(name: str = "router_lr.pkl") -> dict:
    return joblib.load(MODEL_DIR / name)
