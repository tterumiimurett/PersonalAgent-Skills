# Daily World News Briefing for Terumi

## Purpose

Generate a clean, source-first daily briefing for Terumi. The briefing is not a generic news digest: it should focus on global events Terumi is likely to care about and preserve source metadata for follow-up reports and hosted pages.

## Core principle: event-first, multi-source

The briefing unit is an **event/topic**, not a single article.

For each important event:

1. Cluster reports from multiple sources about the same underlying event.
2. Read/inspect the best available sources across perspectives.
3. Produce one concise summary sentence for the event.
4. List all useful sources for that event under `【Sources】`.
5. Preserve source metadata so a later “展开第 N 条” can use every relevant source, not just the first one found.

Example:

```text
【全球重大新闻】
1、中美围绕先进芯片和关键矿物的管制继续外溢到欧洲供应链，欧洲芯片产业被迫在美国技术依赖、中国材料风险和本土高成本之间重新定位；

【Sources】
[全球1]
- Reuters — Chinese and US risks mean EU chip sector faces a 'bleak future' — URL
- FT — Europe chip supply-chain analysis — URL
- Nikkei Asia — Japan/Asia semiconductor supply-chain angle — URL
- EU Commission / official report — URL
```

One event can have many sources. Do not create multiple briefing items just because Reuters, FT, Nikkei, and Zaobao all covered the same story.

## Formatting rule

For readability, keep citation/source details at the end of the briefing, not inline after every item.

```text
【每天100秒知天下】YYYY年M月D日 星期X 工作愉快 平安喜乐！

【全球重大新闻】
1、...
2、...

【研究/论文定点投送】
1、...

【今日深读试探】
1、...

【Sources】
[全球1]
- Reuters — title — URL
- Nikkei Asia — title — URL
[研究1]
- arXiv — title — URL
[深读1]
- Simon Willison — title — URL
```

Each numbered item must map to at least one source entry. High-impact or controversial items should prefer 2+ sources when available. Do not include unsourced items.

## Must-know news criteria

Prioritize:

1. China-US relations, macroeconomics, and technology strategy.
2. Geopolitics and war, especially when tied to energy, supply chains, markets, alliances, or great-power competition.
3. Major actions by tech/industrial giants: OpenAI, Anthropic, Google, Meta, Microsoft, NVIDIA, Apple, Tesla, Huawei, Alibaba, Tencent, ByteDance, etc.
4. Systemic risks: banking/markets, supply chains, energy chokepoints, cyberattacks, critical infrastructure, large-scale data leaks, AI/compute concentration.
5. Japan economy and Japan's view on China-US competition.

Deprioritize or omit ordinary local livelihood news, entertainment/culture, celebrity items, narrow local crime, and local weather/disasters unless they have broad economic, supply-chain, geopolitical, or systemic-risk impact.

## Source pools

### Pool A — hard news, policy, markets

Use these for the main must-know section. Avoid Reuters-only output; actively diversify sources.

#### Global wire / broad news

- Reuters — primary international wire; markets, geopolitics, energy, tech business.
- AP News — global wire; useful for China/US/business/technology context.
- BBC News — global business and explainers; use when it adds context.

#### Asia / China-US / Japan perspective

- Lianhe Zaobao / 联合早报 — high-priority source for China-US relations and Chinese-language international perspective. Direct official RSS endpoints were not found in initial testing, but third-party feed endpoints worked:
  - https://plink.anyfeeder.com/zaobao/realtime/world
  - https://plink.anyfeeder.com/zaobao/realtime/china
  Treat third-party feeds as headline discovery; verify important items on zaobao.com.sg before deep reporting.
- Nikkei Asia / 日经亚洲 — high-priority source for Japan economy, Asian business, China-US from Japanese/Asian perspective.
  - Official RSS: https://asia.nikkei.com/rss/feed/nar
  - Info page: https://info.asia.nikkei.com/rss

#### Financial / elite press

- Financial Times — high-priority for macro, China, technology, markets; RSS tested working:
  - https://www.ft.com/?format=rss
  - https://www.ft.com/world?format=rss
  - https://www.ft.com/china?format=rss
  - https://www.ft.com/technology?format=rss
- The Economist — high-priority for world, China, business context; some RSS tested working:
  - https://www.economist.com/the-world-this-week/rss.xml
  - https://www.economist.com/china/rss.xml
  - https://www.economist.com/business/rss.xml
  - generic https://www.economist.com/rss returned 403 during testing.
- Washington Post — use for US politics/policy/world/business when relevant; RSS tested working:
  - https://feeds.washingtonpost.com/rss/world
  - https://feeds.washingtonpost.com/rss/business
- New York Times — use for world/business/technology/Asia context; RSS tested working:
  - https://rss.nytimes.com/services/xml/rss/nyt/World.xml
  - https://rss.nytimes.com/services/xml/rss/nyt/Business.xml
  - https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml
  - https://rss.nytimes.com/services/xml/rss/nyt/AsiaPacific.xml

#### Official sources

- US: White House, U.S. Treasury, Federal Reserve, USTR, Department of Commerce, BIS.
- China: Ministry of Foreign Affairs, Ministry of Commerce, PBOC, NDRC, MIIT, Customs, Xinhua/CCTV for official-line confirmation.
- International: EU Commission, NATO, IMF, World Bank, WTO, IEA, UN.

## Event clustering workflow

Daily run should do this sequence:

1. Collect candidates from source pools.
2. Normalize title, source, URL, timestamp, snippet, category, and raw source text when accessible.
3. Cluster near-duplicate stories into event groups using headline/content similarity and shared entities.
4. Score each event group by:
   - must-know relevance
   - China-US / macro / tech strategy / Japan economy / geopolitics / systemic risk impact
   - source diversity and reliability
   - freshness
   - availability of official/primary source
5. Select the strongest event groups, not the strongest individual articles.
6. Write one sentence per event group.
7. In Sources, include multiple source bullets under the same item number.
8. Save event-group metadata under `/home/clawdbot/public/archive/items/` when feasible.

Suggested metadata shape:

```json
{
  "id": "2026-07-04-global-01",
  "event_title": "...",
  "brief_sentence": "...",
  "category": ["china_us", "tech_strategy"],
  "why_it_matters": "...",
  "sources": [
    {"name": "Reuters", "title": "...", "url": "...", "published_at": "..."},
    {"name": "Nikkei Asia", "title": "...", "url": "...", "published_at": "..."}
  ],
  "followup_ready": true
}
```

## Pool B — research and focused papers

Every daily briefing must include a research/paper section, even if it says no strong candidate today. Research items should also be event/topic clustered when multiple pages cover the same paper/project.

Priority themes:

1. duplex speech models and evaluation
2. full-duplex conversation, turn-taking, barge-in, backchanneling, echo cancellation, spoken dialogue evaluation
3. robot evaluation / embodied AI evaluation / manipulation benchmarks / robot foundation model evaluation
4. AI evaluation more broadly when clearly relevant

Sources:

- arXiv searches across cs.CL, cs.AI, cs.RO, cs.LG, cs.SD, eess.AS.
- Semantic Scholar for citation/context when useful.
- OpenReview and conference pages: NeurIPS, ICML, ICLR, ACL, Interspeech, RSS, CoRL.
- Company/research blogs when they announce relevant models or evals.

## Pool C — OPML deep-read trial sources

These are convenience/trial sources, not must-push sources. Include at most 1-3 items/day, only when they match Terumi's interests or are high-signal.

Initial high-priority trial:

- Simon Willison — LLM engineering, agent/tooling practice.
- Dwarkesh Patel — AI/economics/scaling interviews.
- Construction Physics — manufacturing, energy, industrial capacity.
- Krebs on Security — security and systemic cyber risk.
- Mitchell Hashimoto — developer tools / infrastructure.

Medium-priority trial:

- Gary Marcus, Gwern, Pluralistic, Rachel by the Bay, Matklad, Troy Hunt, Jeff Geerling, Eli Bendersky, Daring Fireball, Where's Your Ed At.

All other OPML feeds are candidate sources but should not flood the briefing. Promote/demote based on explicit feedback.

## Archive-first storage policy

Do not impose a rigid Papers/News/Strategy taxonomy yet. Terumi prefers a one-month trial archive and later clustering based on actual interests.

Use:

```text
/home/clawdbot/public/archive/
├── daily-briefings/   # daily briefing markdown/json snapshots
├── items/             # per-event source metadata, normalized records
├── pages/             # hosted deep-dive pages only when Terumi asks
└── assets/            # figures/images/files used by generated pages
```

During the first month, save all daily news/paper/deep-read metadata under `archive`. After enough feedback and generated pages exist, analyze what Terumi actually read/asked about and propose topic-based categories. Do not prematurely split into Papers/News/Strategy.

## Daily output requirements

Include three sections:

1. `【全球重大新闻】` — 8-12 event groups, clean and source-backed.
2. `【研究/论文定点投送】` — 1-4 paper/research groups about duplex speech and robot/AI evaluation; if none are strong, say so and include the best search direction instead of weak filler.
3. `【今日深读试探】` — 0-3 items from the OPML/blog source pool.

Then include `【Sources】` mapping every item to one or more source URLs.

## Follow-up and hosted pages

Do not auto-generate hosted pages for every briefing item. If Terumi says “展开第 N 条” or “做成网页”, read all sources in that event group and generate a focused hosted report under `/home/clawdbot/public/archive/pages/` for now.

For a hosted paper/report interpretation page, use the responsive desktop `column-article` workflow. Do not generate a separate mobile/WeChat page unless Terumi explicitly requests one.

## Personalization loop

Terumi will browse titles first and only ask about interesting items. Treat silence/non-follow-up as weak negative feedback; treat explicit “多来点/保留/删掉/太吵/太浅/展开” as direct preference updates.

Never overfit to clicks alone: retain must-know items even if they are not personally fun, but keep them clean and minimal.
