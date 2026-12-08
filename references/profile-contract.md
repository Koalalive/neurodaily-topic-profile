# Generated profile contract

The generated file is a single portable wrapper:

```json
{"format": "neurodaily.profile", "version": 1, "config": {}}
```

`config` contains:

- `profile`: topic slug
- `disciplines`: the topic and its subtopics
- `global_keywords`: aliases and subtopics
- `search.query`: quoted boolean query
- `search.authors`: optional tracked scholar names
- `search.author_mode`: `intersect` or `track`
- `sources`: enabled source presets, including `conferences` and `google_news_zh`
- `windows`: lookback windows
- `policy_feeds`: optional policy/news RSS
- `journals`: user-approved field journals

`windows` uses these keys (unknown keys are ignored on import):

```json
{"daily_paper_hours": 36, "manual_paper_hours": 240,
 "daily_trials_hours": 36, "trials_hours": 168,
 "funding_hours": 168, "news_hours": 36, "other_lookback_days": 7}
```

`daily_trials_hours` is the daily trial window; `trials_hours` is the manual
trial window and also bounds conferences.

`sources.google_news_zh` uses NeuroDaily's built-in Chinese query defaults.
Custom `queries` are not portable yet: the importer drops source fields outside
its allow-list, so keep `google_news_zh` to `enabled`/`max_results`/`lookback_days`.

No passwords, API keys, SMTP settings, recipient addresses or local paths.
