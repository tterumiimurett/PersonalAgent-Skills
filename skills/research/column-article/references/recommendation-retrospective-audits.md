# Recommendation Retrospective Audits

Use this procedure when Terumi asks for every article or paper previously “strongly recommended” over a date range.

## Scope first

Define a strict inclusion rule before counting:

- Include items explicitly labeled `强推`, `最值得读`, or equivalent high-confidence language.
- Include a later corrective follow-up that explicitly reclassified an earlier recommendation as a strong push and produced the corresponding column.
- Exclude ordinary candidates, routine research pushes, `今日深读试探`, and items merely described as relevant unless the user asks for the broader inventory.
- State the scope in the answer so “all recommendations” is not confused with “all strong recommendations”.

## Source order

1. Inspect the original archive or daily-briefing files for the requested dates. These are the primary historical record.
2. Search exact positive markers such as `**强推`, `强推 / 已生成专栏`, and `最值得读`; do not treat negative statements such as `今日没有强推` as positive matches.
3. Use session history secondarily to recover pre-archive items, corrective follow-ups, or later reclassifications.
4. Deduplicate by versionless arXiv ID, DOI, canonical URL, and normalized title. A renamed/revised page is not a new recommendation unless the underlying work is different.
5. Separate the historical fact “was strongly recommended” from current artifact availability.

## Artifact verification

For every included item, report:

- recommendation date
- exact title and stable source URL
- one-sentence reason it was pushed
- hosted column URL, if one was produced
- current artifact state: present/verified, historical link only, or missing

Do not infer that every hosted page was a strong recommendation, and do not remove a historically valid strong push merely because its current hosted artifact is missing. If an archive contains a placeholder URL but the actual published directory now exists, use the current verified route and note that the archive was stale.

## Output shape

Present a chronological, month-grouped list, followed by a short thematic synthesis. If useful, add a clearly labeled “top items to reread” subset, but keep it separate from the complete inventory.

## Completeness check

Before finalizing:

- scan the entire requested date range, including days with JSON-only archives
- inspect both archive records and relevant session follow-ups
- distinguish positive and negative uses of `强推`
- calculate the total from the deduplicated final list
- disclose gaps such as missing archive days or unavailable historical artifacts
