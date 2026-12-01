# Build the tactical report in Power BI Desktop

Status: build pack supplied; no `.pbix` has been created or verified. The working interactive portfolio dashboard is `reports/dashboard.html`. Power BI is a separate implementation task and should not yet be claimed as a completed dashboard on a CV.

## Import and model

1. Run `python src/build.py` first to generate the local processed CSVs.
2. Open Power BI Desktop on Windows. Select **Get data → Text/CSV**, load `data/processed/tactical_events.csv`, and name the table `Events`.
3. In Power Query, set `event_id`, `team`, `player`, `type`, `shot_outcome`, `pass_type` to Text; `match_id`, `event_index`, `period`, `minute`, `second`, `pass_complete` to Whole number; coordinates, `elapsed_minute`, `xg` to Decimal number. Do not replace null coordinates with zero. The first data row must be headers.
4. Import `tactical_summary.csv` as `TeamSummary`. Set numeric columns to their numeric types. Keep TeamSummary disconnected, or use a separate team dimension if combining summary and event visuals.
5. Add the measures from `measures.dax` to `Events`, one at a time using **New measure**. The supplied M query is an optional alternative to the Events import; change its single absolute file path first.

## Page 1 Match overview

Use a 16:9 canvas, white background, navy titles, Arsenal red and Leicester blue.

- Title: Arsenal 2–1 Leicester City, 14 February 2016.
- Add a `Events[team]` slicer (default both). Add cards for Shots, Expected Goals, Shot Goals, Pass Completion and Pressure Events.
- Add a line chart: X = `Events[elapsed_minute]` (continuous); Y = Cumulative xG; Legend = team. The xG measure uses all event timestamps, so it carries forward between shots. It preserves team selection while clearing event-time filters.
- Add a scatter chart filtered to type = Shot: X = x, Y = y, Size = Expected Goals, Details/Values = event_id, Legend = team, Tooltips = player, minute, shot_outcome. Fix axes to x 0–120, y 0–80 and reverse y where supported. Both teams' coordinates attack to the right. Use the supplied shot-map PNG instead if Desktop's chart options distort the pitch proportions.
- Add `reports/passing_network.png` as an image. This is a static pre-first-substitution network, so label it clearly and do not suggest that slicers change it.
- Add a footer: Source StatsBomb Open Data; add `reports/statsbomb-logo.png`. Include: bubble size denotes xG; xG is provider-supplied, not a model trained here; dismissal changes match conditions.

## Acceptance checklist before updating the CV

- Both teams selected: Shots and Expected Goals match `tactical_summary.csv` totals.
- Select one team: cards and timeline agree with that team's CSV row.
- Reset slicers: total match score is 2–1; clarify that Shot Goals excludes own goals in general.
- Timeline ends at the same xG totals as the cards.
- Chart tooltips and null handling are correct; save `football_tactical_analysis.pbix`, refresh, close and reopen successfully.
- Export report screenshots after verification. Then add the `.pbix` (if size permits) and screenshots to GitHub and change the CV wording to include Power BI.
