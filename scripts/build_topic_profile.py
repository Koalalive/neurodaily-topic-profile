#!/usr/bin/env python3
"""Build a portable NeuroDaily profile from a guided topic description."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_WINDOWS = {
    "daily_paper_hours": 36,
    "manual_paper_hours": 240,
    "daily_trials_hours": 36,
    "trials_hours": 168,
    "funding_hours": 168,
    "news_hours": 36,
    "other_lookback_days": 7,
}

MAX_QUERY_CHARS = 1800
_QUERY_RESERVED = {"AND", "OR", "NOT", "NEAR"}
_QUERY_SPECIAL = set(' \t\r\n"\\()=')


def clean(value) -> str:
    return " ".join(str(value or "").split())


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", clean(value).casefold()).strip("-")[:60] or "topic"


def quote(term: str) -> str:
    """Render one query term safely for NeuroDaily's Boolean parser.

    Returns "" for blank terms so callers can drop them from the OR-join.
    """
    term = clean(term)
    if not term:
        return ""
    upper = term.upper()
    needs_quote = (
        any(ch in _QUERY_SPECIAL for ch in term)
        or upper in _QUERY_RESERVED
        or upper.startswith("NEAR/")
        or bool(re.fullmatch(r"#\d+", term))
    )
    return json.dumps(term, ensure_ascii=False) if needs_quote else term


def unique(values) -> list[str]:
    out, seen = [], set()
    for value in values or []:
        value = clean(value)
        if value and value.casefold() not in seen:
            seen.add(value.casefold())
            out.append(value)
    return out


def build(topic: dict) -> dict:
    name = clean(topic.get("topic"))
    if not name:
        raise ValueError("topic is required")
    author_mode = str(topic.get("author_mode", "intersect")).strip().lower() or "intersect"
    if author_mode not in ("intersect", "track"):
        raise ValueError("author_mode must be 'intersect' or 'track'")
    aliases = unique([name, *(topic.get("aliases") or [])])
    subtopics = unique(topic.get("subtopics") or [])
    mesh = unique(topic.get("mesh_terms") or [])
    exclude = unique(topic.get("exclude") or [])
    terms = unique([*aliases, *subtopics])
    query = " OR ".join(word for word in (quote(term) for term in terms[:8]) if word)
    if exclude:
        excluded = [word for word in (quote(term) for term in exclude) if word]
        if excluded:
            query = f"({query}) AND NOT (" + " OR ".join(excluded) + ")"
    if not query:
        raise ValueError("topic produced an empty query; add a specific term")
    if len(query) > MAX_QUERY_CHARS:
        raise ValueError(f"query is {len(query)} characters; NeuroDaily allows at most "
                         f"{MAX_QUERY_CHARS}. Trim aliases/subtopics.")
    journals = []
    for row in topic.get("journals") or []:
        row = {"name": row} if isinstance(row, str) else dict(row)
        if clean(row.get("name")):
            journals.append({"name": clean(row["name"]), "url": row.get("url", ""),
                             "rss": row.get("rss", ""), "category": row.get("category", "topic"),
                             "impact_factor": row.get("impact_factor"),
                             "jcr": row.get("jcr", ""), "cas": row.get("cas", ""),
                             "metric_year": row.get("metric_year"),
                             "aliases": list(row.get("aliases") or []),
                             "issns": list(row.get("issns") or [])})
    sources = topic.get("sources") or {
        "journal": {"enabled": True, "max_results": 200, "lookback_days": 2},
        "pubmed": {"enabled": True, "max_results": 500, "lookback_days": 2},
        "biorxiv": {"enabled": True, "max_results": 200, "lookback_days": 2},
        "arxiv": {"enabled": False},
        "trials": {"enabled": True, "max_results": 100, "lookback_days": 2},
        "conferences": {"enabled": True, "max_results": 50, "lookback_days": 365},
        "google_news_zh": {"enabled": True, "max_results": 100, "lookback_days": 2},
        "policy": {"enabled": True, "max_results": 100, "lookback_days": 2},
    }
    config = {
        "profile": slug(topic.get("profile")) if clean(topic.get("profile")) else slug(name),
        "disciplines": [{"name": name, "keywords": terms, "mesh_terms": mesh,
                         "arxiv_cats": [], "bio_cats": [], "enabled": True}],
        "global_keywords": terms,
        "search": {"query": query, "authors": unique(topic.get("scholars") or []),
                   "author_mode": author_mode,
                   "sets": {}, "journal_mode": "prefer",
                   "journals": [row["name"] for row in journals], "sort": "relevance"},
        "sources": sources,
        "windows": dict(DEFAULT_WINDOWS, **(topic.get("windows") or {})),
        "policy_feeds": unique(topic.get("policy_feeds") or []),
        "journals": journals,
    }
    return {"format": "neurodaily.profile", "version": 1, "config": config}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    parser.add_argument("--out", default="neurodaily-topic.json")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.topic).read_text(encoding="utf-8"))
        profile = build(data)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    print(f"{profile['config']['profile']}: {len(profile['config']['global_keywords'])} terms, "
          f"{len(profile['config']['journals'])} journals -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
