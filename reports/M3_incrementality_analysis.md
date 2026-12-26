## M3 — Incrementality Analysis: City Rollout Difference-in-Differences

### Objective
Estimate whether the earlier rollout of Boost in Bengaluru, Hyderabad, Pune and Chennai was associated with a change in delivered GMV compared with the five cities that had not yet launched Boost.

### Experimental design
- **Treatment cities:** Bengaluru, Hyderabad, Pune and Chennai.
- **Comparison cities:** Ahmedabad, Delhi, Jaipur, Kolkata and Mumbai.
- **Treatment date:** 1 June 2026.
- **Pre-treatment period:** 6 April–31 May 2026.
- **Comparison period:** 1 June–26 July 2026. Later-launch cities were excluded after 26 July to avoid contamination from their own rollout.
- **Outcome:** Daily delivered GMV, using item value in INR.

### Parallel-trends diagnostics
The initial pre-trend regression produced an interaction p-value of 0.7730. A second robustness test using HAC standard errors and seven lags produced a p-value of 0.2876, with a daily gap-trend estimate of ₹62.10 and a 95% confidence interval from −₹52.35 to ₹176.55.

Neither test detected a statistically significant linear pre-treatment trend difference. However, failure to reject the null hypothesis does not prove parallel trends.

### Difference-in-Differences estimate
A regression with city and date fixed effects estimated a positive treatment effect of **₹4,117.62 additional daily GMV per early-launch city**.

- P-value: 0.1525
- 95% confidence interval: −₹1,523.10 to ₹9,758.35

The estimate was not statistically significant at the 5% level. The confidence interval includes zero, so the analysis does not establish that the early rollout caused an increase in GMV.

### Placebo test
A fake rollout date of 1 May 2026 was tested using only pre-treatment observations.

- Placebo estimate: +₹2,402.50 per day
- P-value: 0.4158
- 95% confidence interval: −₹3,384.64 to ₹8,189.64

The placebo effect was not statistically significant. This is a reassuring diagnostic, but a single placebo date cannot rule out all possible biases.

### Comparison with attributed ROAS
The separate click-attribution analysis produced an attributed ROAS of **3.76x**, based on delivered orders matched to the same customer's click at the same restaurant within seven days, using last-click attribution.

This is not incremental ROAS. The DiD analysis did not establish a statistically significant causal GMV lift, so a reliable incremental ROAS cannot be claimed from this experiment.

### Limitations
1. Only nine city clusters are available. Conventional cluster-robust standard errors can be unreliable with so few clusters.
2. City rollout was not randomized, so differences in rollout selection may affect the estimate.
3. Parallel trends cannot be proven by non-significant pre-trend tests.
4. The placebo analysis tested one fake rollout date.
5. The outcome is city-level GMV, not restaurant-level incremental revenue attributable exclusively to Boost.
6. Other city-specific changes during the rollout period may influence GMV.

### Business conclusion
The estimated city-level GMV effect is positive, but the available evidence is insufficient to conclude that the Boost rollout caused an increase in GMV. Attributed ROAS of 3.76x should be presented as an attribution metric, not as proof of incremental advertising effectiveness. A longer observation period and stronger experimental design with more treatment and control units would improve confidence in the causal estimate.