# Japanese hospitality corporate due diligence

Reusable source-first workflow for investigating a Japanese ryokan/hotel brand, operator, related projects, management, hiring, reviews, and operating continuity.

## 1. Resolve the entity before researching the business

A facility name (屋号・施設名称) is often not a legal company name.

1. Record the exact facility name, former name, address, phone, and official domain.
2. Search the National Tax Agency Corporate Number Publication Site (国税庁法人番号公表サイト) for the exact and partial name.
3. If no entity matches, do **not** conclude that the business is unregistered. State that the queried name appears to be a trade/facility name and identify the operator from:
   - the facility's legal/privacy/company pages;
   - the operator's official company overview;
   - local-government or tourism-association listings;
   - booking/legal disclosure pages.
4. Search former names and include corporate history/closed records when available. A shared address or representative does not prove that two companies are legally identical.
5. For prefecture-level verification, use the NTA downloadable CSV and search all current records. Preserve the download date because the dataset is point-in-time.

## 2. Build an evidence hierarchy

Use this order and label lower tiers explicitly:

- **Primary/high:** NTA registry data, commercial registry certificates, prefectural/municipal pages, permits, company original notices, official operator pages.
- **Corroborating/medium:** local tourism associations, industry associations, OTA pages, recruitment platforms, channel partners.
- **Weak:** search snippets, map/review aggregators, social posts, blogs, unsourced directories.

For every material claim provide the direct URL and either publication date or `accessed YYYY-MM-DD`. Do not let an undated current page silently stand in for a historical fact.

## 3. Separate ownership, operation, distribution, and branding

For every related facility classify the relationship using the source's exact wording:

- owned asset / 不動産所有;
- directly operated / 運営;
- management contract / 運営受託;
- business succession / 事業承継;
- distribution or membership partnership;
- shared brand only.

A hotel appearing on a chain or membership site does not establish common ownership. If the partner page says `運営会社が異なります`, treat it as a sales/distribution relationship. Likewise, `運営受託` and `事業承継` do not by themselves prove ownership of land, buildings, or hot-spring rights.

## 4. History and management checks

Construct a dated timeline from original notices where possible:

- opening;
- renaming/rebranding;
- operator changes;
- management contracts and business succession;
- closures, disaster interruptions, renovations, and reopening.

List only publicly confirmed executives. Keep facility managers, chefs, and public-facing staff separate from statutory management. If only one representative director is disclosed, say that the rest of the board/shareholding/control structure is not public rather than inferring it.

## 5. Assets and projects

Describe public-facing operating assets separately from legal ownership:

- room inventory/types;
- baths and source characteristics;
- restaurants, banquet rooms, shops, transport, parking, gardens;
- related facilities and geographic portfolio.

Do not call these company-owned real estate without land/building registry evidence. Recommended follow-up documents include full commercial registry, closed registry, land/building registry, mortgage entries, lodging permit, hot-spring use permit, source analysis certificate, fixed-asset tax schedule, and management/lease agreements.

## 6. Customers, cooperation, and recruiting

Distinguish:

- booking channels and OTAs;
- membership/distribution partners;
- government travel-support programs;
- suppliers or branded ingredients;
- media/influencer promotion;
- charitable programs;
- material customer contracts.

Marketing mentions are not proof of a material commercial contract. For hiring, record roles, work patterns, employment type, compensation, recruiter/contact, and posting freshness. An evergreen careers page is a continuity signal but not proof of current vacancies or headcount.

## 7. Reviews and operating continuity

For map reviews capture, if accessible:

- platform, rating, review count, snapshot date;
- last 12–24 months of review dates;
- recurring positive and negative themes;
- suspicious bursts or duplicated language.

Do not report an embedded rating without noting that review count/date may be unavailable. Hotel-curated testimonials are marketing, not independent review evidence.

Assess continuity with multiple independent signals:

- official site and phone active;
- booking engine has future inventory/plans;
- OTA inventory remains live;
- current government/tourism listings;
- recent social/news activity;
- active recruitment;
- current notices about closures or renovations.

An accessible website alone does not prove operation. Conversely, a stale news page does not prove closure if future inventory and independent listings remain live.

## 8. Useful retrieval workarounds

- When ordinary search HTML is rate-limited or poorly localized, a text-rendering proxy such as `https://r.jina.ai/http://search.yahoo.co.jp/search?p=...` can expose snippets. Treat snippets as discovery leads only; fetch the original source before relying on a claim.
- Old Japanese corporate sites may be HTTP-only or have obsolete TLS. A text proxy can recover readable content, but disclose that retrieval method and prefer registry/government corroboration.
- NTA downloadable prefecture files are useful when the interactive search is ambiguous. Search the Unicode CSV for exact/variant names and record the dataset update date.

## 9. Recommended report structure

1. Scope and entity resolution
2. Legal operator and management
3. Business model and project portfolio
4. Dated history
5. Operating assets vs verified ownership
6. Customers/channels/cooperation
7. Recruiting and personnel signals
8. Map reviews and reputation
9. Operating-continuity assessment
10. Gaps, risks, and documents to obtain
11. Source table with URL, publication/access date, and evidence grade

Use calibrated conclusions such as: `the facility appears to remain bookable and operating, while legal-entity succession, asset title, and financial continuity remain unverified.`