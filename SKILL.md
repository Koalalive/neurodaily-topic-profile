---
name: neurodaily-topic-profile
description: Work with a user over multiple turns to design a NeuroDaily retrieval profile for a topic in any field. Refine vocabulary, sources and coverage, preview the configuration, and export one validated portable neurodaily.profile JSON.
metadata:
  version: 1.3.0
---

# NeuroDaily Topic Profile

Build a **topic/field-driven** NeuroDaily profile. This is different from
`neurodaily-scholar-profile`:

| Skill | Subject |
|---|---|
| `neurodaily-scholar-profile` | one researcher, lab or team |
| `neurodaily-topic-profile` | a topic/field, e.g. drug delivery |

## When to use

Use when the user says things like:

- "I want to monitor drug delivery"
- "build me a NeuroDaily config for mRNA vaccines"
- "I care about CAR-T, not one particular PI"
- "make a field profile with journals and preprints"

Do **not** use it to infer an individual's interests from their publication list;
use the scholar-profile skill for that.

## Guided conversation

Ask one focused question at a time and reuse what the user has already supplied.
Keep an editable `topic.json` draft and update the relevant fields after each
answer. Mark user choices, suggestions and unresolved gaps in the conversation.

1. Confirm the research question, subtopics and scope. Ask about languages,
   region and content types when they change the plan.
2. Propose synonyms, translations, acronyms, discipline categories and verified
   controlled vocabulary. Review exclusions and avoid losing relevant subtopics.
   See [topic discovery](references/topic-discovery.md).
3. Review every source in [the source coverage guide](references/source-coverage.md),
   including public field-specific RSS and JSON feeds. Propose settings grouped
   by content type, then review enabled sources, queries, limits and windows.
   Review the actual topic terms for Chinese Google News whenever it is enabled.
4. Confirm journals, optional scholar tracking and how strict the filters
   should be. `author_mode: "track"` adds an author's coverage to the topic.
   `"intersect"` restricts paper matches to the topic and author together.
5. Build a preview. Show the proposed query, source coverage and gaps, journal
   mode and windows. Incorporate the user's corrections into `topic.json`
   and rebuild. Use a separate filename for the final, user-reviewed export.

## Build

The builder loads `topic.json` through a Pydantic model. Save only configuration choices in that file. Install the skill dependency once with `python -m pip install -r requirements.txt`. A minimal working draft looks like this.

```json
{
  "topic": "drug delivery",
  "aliases": ["drug delivery systems", "controlled release"],
  "subtopics": ["nanoparticles", "liposomes", "mRNA delivery"],
  "scholars": [],
  "author_mode": "intersect",
  "mesh_terms": ["Drug Delivery Systems"],
  "exclude": ["veterinary"],
  "sources": {
    "pubmed": {"enabled": true, "max_results": 0, "lookback_days": 7},
    "europe_pmc": {"enabled": true, "max_results": 0, "lookback_days": 7},
    "google_news_zh": {"enabled": true, "query": "药物递送 OR 控释"}
  },
  "journals": [
    {"name": "Journal of Controlled Release"},
    {"name": "Advanced Drug Delivery Reviews"},
    {"name": "Biomaterials"}
  ],
  "policy_feeds": []
}
```

The example shows selected fields. Write the choice for each source explicitly in a reviewed draft. Optional keys include `profile`, `arxiv_cats`, `bio_cats`, `query`, `sets`, `rules`, `journal_mode` and `windows`. `query` overrides the generated OR query before exclusions are applied. `rules` accepts `news`, `policy` and `trial` keys.

Build and validate the preview, then use the same commands with the agreed final path.

```bash
python scripts/build_topic_profile.py topic.json --out neurodaily-topic.json
python scripts/validate.py neurodaily-topic.json
```

If NeuroDaily is installed:

```bash
neurodaily profile validate neurodaily-topic.json
neurodaily profile import neurodaily-topic.json --name <profile-slug> --dry-run
```

## Quality rules

- Never fabricate publications, journal names, metrics or MeSH terms.
- Add topic-specific vocabulary, even when the starting label is broad.
- Keep excluded terms explicit and review them with the user.
- Keep the selected keywords, sources and journals visible for review. Apply the request to export as a file and leave importing to the user unless they ask you to import it.
- Report which sources are enabled/disabled and why.
- If the topic is ambiguous, ask a clarifying question rather than guessing.

## Files

- `scripts/profile_draft.py` — Pydantic model for the conversation draft
- `scripts/build_topic_profile.py` — topic.json → portable profile
- `scripts/validate.py` — strict JSON/schema/type/URL validation with field paths
- `scripts/conformance.py` — validate against the real NeuroDaily app when importable
- `references/topic-discovery.md` — interview and vocabulary discovery guide
- `references/profile-contract.md` — generated NeuroDaily profile shape
- `examples/drug-delivery/` — worked example
