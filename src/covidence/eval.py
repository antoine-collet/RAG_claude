"""Evaluation vs EBM-NLP token-level annotations.

Approach: convert predicted verbatim spans into a per-token binary vector aligned
with the gold .tokens sequence, then compute token-level P/R/F1 per class.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np


def _normalize(s: str) -> str:
    return s.lower().strip()


def spans_to_token_labels(spans: Iterable[str], tokens: list[str]) -> list[int]:
    """Mark a token as 1 if it appears inside any predicted span.

    Uses whitespace-split token matching on a sliding window. Case-insensitive.
    This is a pragmatic approximation — exact character offsets from the LLM
    would be stricter, but abstracts' tokenization in EBM-NLP already differs
    from model output, so token-window matching is the lowest-friction bridge.
    """
    labels = [0] * len(tokens)
    tok_lower = [_normalize(t) for t in tokens]

    for span in spans:
        span_toks = [_normalize(t) for t in span.split() if t.strip()]
        if not span_toks:
            continue
        L = len(span_toks)
        for i in range(len(tok_lower) - L + 1):
            if tok_lower[i : i + L] == span_toks:
                for k in range(i, i + L):
                    labels[k] = 1
    return labels


@dataclass
class TokenF1:
    precision: float
    recall: float
    f1: float
    tp: int
    fp: int
    fn: int


def token_f1(pred: list[int], gold: list[int]) -> TokenF1:
    p = np.asarray(pred, dtype=int)
    g = np.asarray(gold, dtype=int)
    tp = int(((p == 1) & (g == 1)).sum())
    fp = int(((p == 1) & (g == 0)).sum())
    fn = int(((p == 0) & (g == 1)).sum())
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return TokenF1(precision, recall, f1, tp, fp, fn)


def aggregate(scores: list[TokenF1]) -> TokenF1:
    tp = sum(s.tp for s in scores)
    fp = sum(s.fp for s in scores)
    fn = sum(s.fn for s in scores)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return TokenF1(precision, recall, f1, tp, fp, fn)
