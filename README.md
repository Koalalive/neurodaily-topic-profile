# NeuroDaily Topic Profile v1.3.0

An Agent Skill for building a validated [NeuroDaily](https://github.com/Koalalive/neurodaily)
search profile for a **research topic/field**, not for one named scholar.

Examples: drug delivery, mRNA vaccines, CAR-T, neuroimmunology.

For one PI, lab or research team use
[`neurodaily-scholar-profile`](https://github.com/Koalalive/neurodaily-scholar-profile).

## What it does

- asks a short, guided sequence of questions
- turns synonyms, subtopics, exclusions and sources into a boolean query
- optional `scholars[]` tracking with `author_mode: intersect|track`
- includes conference and Chinese Google News source presets
- builds the NeuroDaily profile wrapper
- validates JSON syntax, schema, enums, URLs, sources and journals

## Use

Install the skill's Python dependency from the checkout:

```bash
python -m pip install -r requirements.txt
```

The agent reviews a draft with you across multiple turns and saves one validated NeuroDaily JSON after your revisions. See the [source coverage guide](references/source-coverage.md) for the full list of editable sources.

```bash
python scripts/build_topic_profile.py topic.json --out neurodaily-topic.json
python scripts/validate.py neurodaily-topic.json
```

See [`SKILL.md`](SKILL.md), [`references/topic-discovery.md`](references/topic-discovery.md)
and [`examples/drug-delivery/`](examples/drug-delivery/).

For a check against the real NeuroDaily app (schema, import/export, query
compiler) when it is installed or checked out:

```bash
NEURODAILY_PATH=/path/to/neurodaily python scripts/conformance.py neurodaily-topic.json
```

It skips with exit 0 when NeuroDaily is not importable.

## Install as a skill

```bash
git clone https://github.com/Koalalive/neurodaily-topic-profile.git \
  ~/.claude/skills/neurodaily-topic-profile
```

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
