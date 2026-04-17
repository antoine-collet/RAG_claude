"""EBM-NLP loader.

Corpus layout (ebm_nlp_2_00):
  documents/{PMID}.text
  documents/{PMID}.tokens
  annotations/aggregated/starting_spans/{participants,interventions,outcomes}/{train,test}/{PMID}.AGGREGATED.ann

Each .ann file is a comma-separated sequence of 0/1 per whitespace-separated token
(aligned 1:1 with the .tokens file). Contiguous runs of 1 define entity spans.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import pandas as pd

from .config import settings

CLASS_DIRS = {
    "P": "participants",
    "I": "interventions",
    "O": "outcomes",
}


@dataclass
class Annotated:
    pmid: str
    text: str
    tokens: list[str]
    labels: dict[str, list[int]]  # "P"/"I"/"O" -> 0/1 per token
    spans: dict[str, list[str]]  # "P"/"I"/"O" -> list of span strings


def _read_ann(path: Path) -> list[int]:
    raw = path.read_text().strip()
    sep = "," if "," in raw else None
    return [int(x) for x in (raw.split(sep) if sep else raw.split())]


def _runs_to_spans(tokens: list[str], labels: list[int]) -> list[str]:
    spans: list[str] = []
    i, n = 0, len(labels)
    while i < n:
        if labels[i] == 1:
            j = i
            while j < n and labels[j] == 1:
                j += 1
            spans.append(" ".join(tokens[i:j]))
            i = j
        else:
            i += 1
    return spans


def _ann_dir(root: Path, cls: str, split: str) -> Path:
    return root / "annotations" / "aggregated" / "starting_spans" / CLASS_DIRS[cls] / split


def iter_pmids(split: str = "test", root: Path | None = None) -> Iterator[str]:
    root = root or settings.ebm_nlp_dir
    # PMIDs with P annotations (participants is usually the most complete)
    p_dir = _ann_dir(root, "P", split)
    for f in sorted(p_dir.glob("*.AGGREGATED.ann")):
        yield f.name.split(".")[0]


def load_one(pmid: str, split: str = "test", root: Path | None = None) -> Annotated:
    root = root or settings.ebm_nlp_dir
    text = (root / "documents" / f"{pmid}.text").read_text()
    tokens = (root / "documents" / f"{pmid}.tokens").read_text().split()

    labels: dict[str, list[int]] = {}
    spans: dict[str, list[str]] = {}
    for cls in ("P", "I", "O"):
        ann_path = _ann_dir(root, cls, split) / f"{pmid}.AGGREGATED.ann"
        if not ann_path.exists():
            labels[cls] = [0] * len(tokens)
            spans[cls] = []
            continue
        lab = _read_ann(ann_path)
        if len(lab) != len(tokens):
            # trim/pad defensively — corpus usually aligns but worker-combined files can drift
            m = min(len(lab), len(tokens))
            lab = lab[:m] + [0] * (len(tokens) - m)
        labels[cls] = lab
        spans[cls] = _runs_to_spans(tokens, lab)

    return Annotated(pmid=pmid, text=text, tokens=tokens, labels=labels, spans=spans)


def load_split(split: str = "test", limit: int | None = None, root: Path | None = None) -> pd.DataFrame:
    rows = []
    for i, pmid in enumerate(iter_pmids(split, root=root)):
        if limit is not None and i >= limit:
            break
        a = load_one(pmid, split, root=root)
        rows.append(
            {
                "pmid": a.pmid,
                "text": a.text,
                "n_tokens": len(a.tokens),
                "p_spans": a.spans["P"],
                "i_spans": a.spans["I"],
                "o_spans": a.spans["O"],
                "p_labels": a.labels["P"],
                "i_labels": a.labels["I"],
                "o_labels": a.labels["O"],
                "tokens": a.tokens,
            }
        )
    return pd.DataFrame(rows)
