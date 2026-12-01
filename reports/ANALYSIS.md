# Arsenal Leicester tactical analysis

The result was 2–1, but the full-match numbers conceal two different match conditions. Leicester generated 1.06 xG before Danny Simpson's dismissal, compared with Arsenal's 0.64. After the dismissal, Arsenal recorded 18 shots worth 2.10 xG; Leicester had two shots worth 0.04 xG.

| Phase | Arsenal shots | Arsenal xG | Leicester shots | Leicester xG |
| --- | ---: | ---: | ---: | ---: |
| Before dismissal | 7 | 0.64 | 5 | 1.06 |
| After dismissal | 18 | 2.10 | 2 | 0.04 |
| Full match | 25 | 2.75 | 7 | 1.10 |

Arsenal's 84.7% pass completion exceeded Leicester's 57.3%, with 737 and 307 attempted passes respectively. These are descriptive totals: team style, possession, territory, scoreline and numerical advantage all affect them. They do not establish that a particular passing structure caused the result.

The passing network shows completed connections before the first substitution. It provides a starting point for reviewing central and wide combinations on video. It does not measure off-ball runs, defensive shape or average player positioning. The first substitution happened before the dismissal, so this network is not a direct before-and-after comparison of the red card.

![Passing network](passing_network.png)

The xG timeline marks Simpson's dismissal and the subsequent accumulation of Arsenal chances. A useful follow-up would split open-play and set-piece shots, identify possession sequences leading to those chances, and review the associated video. Those checks would help distinguish sustained territorial pressure from a few isolated high-quality chances.

![Expected goals timeline](xg_timeline.png)

## Interpretation limits

This is one historical match, not evidence about current teams. Penalty xG is included; xG is the provider's estimate, not a measured certainty. Comparing rates across unequal phases requires accounting for phase length, and the report therefore presents raw shot and xG totals for each phase. The dismissal is associated with the shift in chances, but this descriptive analysis does not isolate its causal effect.

Data source: StatsBomb Open Data. The custom pressure proxy must not be described as PPDA or a possession-adjusted pressing model.

![StatsBomb](statsbomb-logo.png)
