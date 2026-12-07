# News Source Evaluation Notes

Use this reference when building Terumi's daily world-news briefing pipeline. It records the workflow correction and candidate source-layer skills investigated in the SALMONN-omni/news-push session.

## Workflow correction

For daily news briefings, evaluate the **news source / search layer first**, then evaluate summarization or formatting skills. Do not start by choosing a summarizer. Terumi explicitly corrected this sequence.

Required review fields before recommending or installing a news skill:

- download count
- security posture / risk assessment
- GitHub stars, when a repository exists
- publisher / author identity
- community reputation / maintenance signal
- whether the skill is source-acquisition, summarization, or both

Always present the candidate list and get user confirmation before installing a new source skill or creating a cron job.

## Source-layer candidates checked

### `bbc-news`

- Role: source acquisition via BBC RSS sections: world, business, technology, science, etc.
- Publisher: `ddrayne` on ClawHub community.
- Downloads observed: 6,463 ClawHub downloads; +18 last 7d; +293 last 30d via skill-history.
- GitHub stars: not available from the skill metadata inspected; no repo surfaced in the preview.
- Security: low risk; RSS read-only behavior, no API key, no state-changing action in preview.
- Reputation: good as a stable international source; high skill downloads. Caveat: BBC has a UK/Western editorial angle and should not be the only China/US source.

### `rss-feed-digest`

- Role: generic RSS/Atom source aggregation, filtering, deduplication, Markdown/plain text output.
- Publisher: `zacjiang` on ClawHub community.
- Downloads observed: 2,299 ClawHub downloads; +9 last 7d; +239 last 30d via skill-history.
- GitHub stars: not available from inspected metadata; no repo surfaced.
- Security: low-to-medium risk; Python script fetches feeds and filters, mostly read-only. Inspect full script before install.
- Reputation: promising core source aggregator; enough downloads to consider. Good fit for configured high-quality source pools.

### Installed `blogwatcher`

- Role: long-term RSS/Atom/blog monitoring with local SQLite read/unread state.
- Publisher/repo: JulienTant, fork of Hyaxia/blogwatcher; `github.com/JulienTant/blogwatcher-cli`.
- Downloads: not found during the session.
- GitHub stars observed: 25 stars, 4 forks, 3 open issues, MIT license.
- Security: low-to-medium risk; Go CLI, network reads, local DB; no default credentials.
- Reputation: good for source management, not a standalone global-news importance judge.

### `oo-world-news-api`

- Role: World News API connector via OOMOL `oo` CLI; actions include top-news, search-news, retrieve-news, search-news-sources.
- Publisher: OOMOL; metadata author `OOMOL`; depends on `oomol-lab/oo-cli`.
- Downloads: not found during the session.
- GitHub stars observed for `oomol-lab/oo-cli`: 23 stars, 1 fork, MIT license.
- Security: medium risk; uses third-party connector/account and server-side credentials. Requires `oo` setup and connected World News API.
- Reputation: functionally strong but avoid as first version unless user accepts API/account dependency.

### `news-sentiment-scanner` / `news-sentiment`

- Role: scans RSS/news for market-moving or prediction-market relevant events.
- Publisher: `alexbrc20` on ClawHub community.
- Downloads observed: 1,511 ClawHub downloads; +6 last 7d; +170 last 30d via skill-history.
- GitHub stars: not available from inspected metadata.
- Security: medium risk; curl/jq/python feeds; read-only, but some default Reuters RSS URLs may be stale.
- Reputation: useful as an impact-scoring reference for economic/market-moving events, not the main source layer.

### `openclaw-rss-feeds`

- Role: RSS/Atom digest plugin with CVE enrichment, Ghost CMS drafts, notifications.
- Publisher: Elvatis / npm package `@elvatis_com/openclaw-rss-feeds`.
- Downloads observed: 106 npm downloads last month.
- GitHub stars observed: `elvatis/openclaw-rss-feeds` had 0 stars, 1 fork, 3 open issues.
- Security: not recommended; npm package is deprecated and GitHub repo archived/read-only.
- Reputation: poor for our use due to archived/deprecated status.

### `content-watcher`

- Role: skill claims RSS/blog/news monitoring, but npm package metadata looked like an unrelated old callback utility.
- Publisher: npm author Enrique René for `content-watcher`; ClawHub skill community.
- Downloads observed: 27 npm downloads last month.
- GitHub stars: repository URL from npm returned 404 during investigation.
- Security: not recommended; package/skill identity mismatch and unmaintained signals.
- Reputation: poor; avoid.

## Recommended first-version source stack

Use a source-first stack:

1. `rss-feed-digest` for generic multi-source RSS/Atom aggregation and dedupe.
2. `bbc-news` as one international source, especially world/business/technology/science.
3. Installed `blogwatcher` for maintaining a longer-lived local source pool.

Do not use these by default in the first version:

- `oo-world-news-api` unless Terumi explicitly accepts third-party API/account dependency.
- `openclaw-rss-feeds` because it is deprecated/archived.
- `content-watcher` because package metadata is unreliable.
- `news-sentiment-scanner` as a main source; use only as an auxiliary idea for economic-impact scoring.

## Briefing output target

Terumi wants a concise Chinese briefing similar to:

```text
【每天100秒知天下】YYYY年M月D日 星期X 农历... 工作愉快 平安喜乐！
1、...
2、...
...
【微语】...
```

But the content focus should prioritize:

- globally important news
- China/US actions with economic or policy impact
- technology-development news
- major official actions, regulation, industry, trade, central-bank/fiscal/geopolitical events

Each item should be one sentence. Avoid low-importance filler unless there are not enough major items, and say when coverage is thin rather than padding with weak news.