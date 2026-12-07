# Market/data news HTML article workflow

Use this note when building a Chinese responsive-desktop HTML explainer from current macro/market news.

## Source-first research stack

For claims about macro data and markets, gather primary data plus market interpretation before writing:

1. Primary official releases first:
   - BLS Employment Situation for payrolls, unemployment, participation, wages, hours, revisions.
   - BLS JOLTS for openings, hires, quits, layoffs/discharges.
   - U.S. Department of Labor weekly UI claims PDF for initial and continuing claims.
   - ADP National Employment Report for private-sector high-frequency employment/pay context.
2. Market/news interpretation:
   - Reuters market wrap and analysis for index moves, rate-expectation repricing, asset-class reactions.
   - AP or another major wire for plain-language labor-market interpretation and quotes.
3. Extract exact numbers and distinguish signal types:
   - cooling indicators: payroll miss, downward revisions, sector job losses, falling participation, slower wages/hours.
   - stabilizers: low initial claims, unchanged layoffs, still-elevated openings, stable unemployment.
   - market reaction: index level/percentage, weekly performance, futures/rate probabilities, dollar/gold/oil context.

## Article structure that worked

Responsive desktop version:
- Hero with one-sentence conclusion and 2–3 numeric cards.
- Sticky table of contents at desktop width; collapse naturally through responsive CSS when space is limited.
- Sections: one-eye conclusion, data table, which indicators cooled, market reaction table, logic chain, risks, source URLs.
- Use a wider, card-based layout with readable data tables and succinct callouts.
- Keep the main body at 18px with approximately 1.85 line-height.
- Make tables horizontally scrollable when necessary instead of squeezing columns.
- Do not generate a separate WeChat/mobile file unless explicitly requested.

## Reasoning pattern for “bad data, good market” stories

Frame the logic as a four-step chain:

1. Data softens enough to reduce overheating/inflation concerns.
2. Central-bank tightening odds fall or hold/ easing odds rise.
3. Lower expected discount rates support equity valuations, especially long-duration growth assets.
4. If layoffs/claims/earnings indicators remain stable, markets do not yet price a recession.

Always include the failure modes:
- inflation re-accelerates despite softer jobs;
- labor market shifts from cooling to job-loss spiral;
- valuation/sector crowding overwhelms macro relief.

## “解读” section requirement

For Terumi's news explainers, add a final substantive section named **解读** before sources. “解读” means: what this news may change in the future, what it represents, what it implies, and which deeper forces it reveals.

Switch expert lenses by domain, and explicitly prompt any delegated agent to do so:

- Macro/markets/economy/geopolitics: write from the perspective of a professional macroeconomist or political economist. Analyze policy reaction functions, distributional effects, geopolitical constraints, capital cycles, and second-order impacts.
- Technology/model/paper stories: write from the perspective of the relevant technical expert, e.g. duplex voice model researcher, robotics evaluation expert, AI infrastructure engineer, or machine-learning scientist.
- Industrial/manufacturing stories: write from the perspective of an industrial economist / supply-chain strategist, connecting demand, capacity, bottlenecks, pricing power, and capex cycles.

Avoid weird cross-domain labels such as “SALMONN式解读” for non-SALMONN topics. SALMONN-omni is a visual/page style reference, not a universal analytical lens. For market or labor data, use labels like “宏观经济学家的解读”, “政治经济学视角”, or, when appropriate, “机器学习式类比” only if the analogy genuinely clarifies the issue.

## Verification

After writing `/home/clawdbot/public/<slug>-desktop/index.html`, verify the local and public routes:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8090/<slug-desktop>/
HOST="72.62.250.126"
curl -s -o /dev/null -w '%{http_code}\n' "http://${HOST}:8090/<slug-desktop>/"
```

Using a `HOST` variable avoids raw-IP command scanners while still verifying the public URL.
