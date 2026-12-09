#!/usr/bin/env python3
"""Build a portable NeuroDaily profile from a guided topic description."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from profile_draft import TopicDraft, complete_sources, draft_journals, validate_profile_output
from validate import MAX_QUERY_CHARS, ProfileError, load

DEFAULT_WINDOWS = {
    "daily_paper_hours": 36,
    "manual_paper_hours": 240,
    "daily_trials_hours": 36,
    "trials_hours": 168,
    "funding_hours": 168,
    "news_hours": 36,
    "other_lookback_days": 7,
}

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
    topic = TopicDraft.model_validate(topic).model_dump(exclude_none=True, exclude_unset=True)
    name = clean(topic["topic"])
    author_mode = topic.get("author_mode", "intersect")
    aliases = unique([name, *(topic.get("aliases") or [])])
    subtopics = unique(topic.get("subtopics") or [])
    mesh = unique(topic.get("mesh_terms") or [])
    exclude = unique(topic.get("exclude") or [])
    terms = unique([*aliases, *subtopics])
    query = topic.get("query") or " OR ".join(word for word in (quote(term) for term in terms) if word)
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
    for row in draft_journals(topic.get("journals", [])):
        journals.append({
            "url": "", "rss": "", "category": "topic", "impact_factor": None,
            "jcr": "", "cas": "", "metric_year": None, "aliases": [], "issns": [],
            **row, "name": clean(row["name"]),
        })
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
                         "arxiv_cats": unique(topic.get("arxiv_cats")),
                         "bio_cats": unique(topic.get("bio_cats")), "enabled": True}],
        "global_keywords": terms,
        "search": {"query": query, "authors": unique(topic.get("scholars") or []),
                   "author_mode": author_mode,
                   "sets": topic.get("sets", {}), "journal_mode": topic.get("journal_mode", "prefer" if journals else "any"),
                   "journals": [row["name"] for row in journals], "sort": "relevance"},
        "sources": complete_sources(sources),
        "windows": dict(DEFAULT_WINDOWS, **(topic.get("windows") or {})),
        "policy_feeds": unique(topic.get("policy_feeds") or []),
        "journals": journals,
    }
    if "rules" in topic:
        config["search"]["rules"] = topic["rules"]
    profile = {"format": "neurodaily.profile", "version": 1, "config": config}
    validate_profile_output(profile)
    return profile


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    parser.add_argument("--out", default="neurodaily-topic.json")
    args = parser.parse_args()
    try:
        profile = build(load(args.topic))
        Path(args.out).write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n",
                                  encoding="utf-8")
    except (OSError, ProfileError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"{profile['config']['profile']}: {len(profile['config']['global_keywords'])} terms, "
          f"{len(profile['config']['journals'])} journals -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
