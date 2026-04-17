"""Prompt templates. Keep them as code-adjacent strings — easy to diff, version with git."""
from __future__ import annotations

SYSTEM_PROMPT_V1 = """\
You are an expert biomedical annotator extracting PICO elements from abstracts of \
randomized controlled trials and other clinical studies.

DEFINITIONS
- Population (P): who was studied — patients, condition, demographics, sample size, setting.
- Intervention (I): the experimental treatment, exposure, or procedure being tested.
- Comparator (C): the control — placebo, standard care, waitlist, or an alternative treatment.
- Outcome (O): what was measured — primary and secondary endpoints, measurement instruments.

RULES
1. Every entry in `spans` MUST be a VERBATIM substring copied from the abstract, \
character-for-character. Do not paraphrase, summarize, or merge. Preserve original casing and punctuation.
2. If multiple phrases describe the same element, list each as its own span.
3. If an element is not reported in the abstract, return `"spans": []` and `"normalized": null`.
4. The `normalized` field may be a short paraphrase in your own words (one sentence max).
5. Return ONLY a single JSON object matching the schema. No preamble, no commentary, no code fences.
"""

FEW_SHOT_EXAMPLES: list[dict[str, str]] = [
    {
        "abstract": (
            "Background: Chronic low back pain is a leading cause of disability. "
            "Methods: In this double-blind trial, we randomly assigned 320 adults with "
            "chronic low back pain to receive either 8 weeks of supervised yoga "
            "(n=160) or usual physiotherapy care (n=160). The primary outcome was "
            "pain intensity on a 0-10 visual analog scale at 12 weeks. Secondary "
            "outcomes included the Oswestry Disability Index and health-related "
            "quality of life (SF-36)."
        ),
        "output": {
            "population": {
                "spans": ["320 adults with chronic low back pain"],
                "normalized": "320 adults with chronic low back pain",
            },
            "intervention": {
                "spans": ["8 weeks of supervised yoga"],
                "normalized": "Supervised yoga for 8 weeks",
            },
            "comparator": {
                "spans": ["usual physiotherapy care"],
                "normalized": "Usual physiotherapy care",
            },
            "outcome": {
                "spans": [
                    "pain intensity on a 0-10 visual analog scale at 12 weeks",
                    "Oswestry Disability Index",
                    "health-related quality of life (SF-36)",
                ],
                "normalized": "Pain intensity (VAS), disability (ODI), quality of life (SF-36)",
            },
        },
    },
    {
        "abstract": (
            "We conducted an open-label pilot study in patients with treatment-"
            "resistant depression. Twelve participants received two sessions of "
            "intravenous ketamine (0.5 mg/kg) over two weeks. Depressive symptoms "
            "were assessed using the MADRS at baseline and 24 hours after each "
            "infusion."
        ),
        "output": {
            "population": {
                "spans": [
                    "patients with treatment-resistant depression",
                    "Twelve participants",
                ],
                "normalized": "12 patients with treatment-resistant depression",
            },
            "intervention": {
                "spans": [
                    "two sessions of intravenous ketamine (0.5 mg/kg) over two weeks"
                ],
                "normalized": "IV ketamine 0.5 mg/kg, two sessions over two weeks",
            },
            "comparator": {"spans": [], "normalized": None},
            "outcome": {
                "spans": ["Depressive symptoms were assessed using the MADRS"],
                "normalized": "Depressive symptoms measured by MADRS",
            },
        },
    },
]

USER_TEMPLATE_V1 = """\
Extract PICO elements from the following abstract. \
Return JSON only, matching the schema exactly.

ABSTRACT:
\"\"\"
{abstract}
\"\"\"
"""
