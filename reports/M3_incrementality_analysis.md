## M3 — Incrementality Analysis: City Rollout Difference-in-Differences

### Objective

Estimate whether the earlier rollout of Boost in Bengaluru, Hyderabad, Pune and Chennai was associated with a change in delivered GMV and delivered orders compared with the five cities that had not yet launched Boost.

This observational analysis complements click-attribution metrics by estimating the change associated with the rollout. Attributed revenue and incremental revenue are different measures and should not be interpreted interchangeably.

### Experimental design

- **Treatment cities:** Bengaluru, Hyderabad, Pune and Chennai.
- **Comparison cities:** Ahmedabad, Delhi, Jaipur, Kolkata and Mumbai.
- **Treatment date:** 1 June 2026.
- **Pre-treatment period:** 6 April–31 May 2026.
- **Post-treatment period:** 1 June–26 July 2026. Later-launch cities were excluded after 26 July to avoid contamination from their own rollout.
- **Outcomes:** Daily delivered GMV (item value in INR) and daily delivered order count.

### Parallel-trends diagnostics

The initial pre-trend regression produced an interaction p-value of 0.7730. A second robustness test using HAC standard errors and seven lags produced a p-value of 0.2876, with a daily gap-trend estimate of ₹62.10 and a 95% confidence interval from −₹52.35 to ₹176.55.

Neither test detected a statistically significant linear pre-treatment trend difference. However, failure to reject the null hypothesis does not prove that the parallel-trends assumption holds.

### Difference-in-Differences model

The reproducible implementation is in `analysis/incremental.py`. It reads `database/tomato_ads.duckdb` and estimates models with city and date fixed effects. Standard errors are clustered by city, with the small-sample t-based inference option enabled.

The database contained 1,008 city-day observations across nine cities, covering 6 April–26 July 2026. The treated post-period scaling base was 224 observed city-day rows (four early-rollout cities across 56 post-period dates).

#### Delivered GMV

- **DiD effect per treated city-day:** +₹4,117.62
- **95% confidence interval:** −₹2,518.99 to +₹10,754.24
- **p-value:** 0.1904
- **Scaled post-period estimate:** +₹9,22,347.80
- **Scaled 95% confidence interval:** −₹5,64,254.44 to +₹24,08,950.04

The estimated effect is positive but not statistically significant at the 5% level. The confidence interval includes zero, so the analysis does not establish that the early rollout caused an increase in GMV.

#### Delivered orders

- **DiD effect per treated city-day:** +8.44 orders
- **95% confidence interval:** −0.91 to +17.80
- **p-value:** 0.0709
- **Scaled post-period estimate:** approximately +1,891 orders
- **Scaled 95% confidence interval:** approximately −204 to +3,987 orders

The delivered-orders estimate is also statistically uncertain; its confidence interval includes zero.

#### Incremental ROAS

Early-city post-period ad spend was **₹19,04,663.64**.

Incremental ROAS is calculated as:

`Scaled estimated incremental GMV / Early-city post-period ad spend`

- **Estimated incremental ROAS:** 0.48x
- **95% confidence interval:** −0.30x to +1.26x

This is an observational DiD-based estimate, not a randomized experimental effect. The confidence interval includes zero and spans both negative and positive values. Therefore, 0.48x should be presented as an uncertain point estimate, not as a confirmed return or causal finding.

### Placebo test

A fake rollout date of 1 May 2026 was tested using only pre-treatment observations.

- **Placebo estimate:** +₹2,402.50 per day
- **p-value:** 0.4158
- **95% confidence interval:** −₹3,384.64 to +₹8,189.64

The placebo effect was not statistically significant. This is a useful diagnostic, but a single placebo date cannot rule out all possible biases.

### Comparison with attributed ROAS

The separate seven-day click-attribution analysis produced an attributed ROAS of **3.76x**, based on delivered orders matched to the same customer's click at the same restaurant within seven days, using last-click attribution.

The project's separate 24-hour attribution analysis reported **3.12x**. These figures use different attribution windows and should always be labelled accordingly.

Neither attributed ROAS figure is incremental ROAS. The DiD point estimate is 0.48x, but it is statistically uncertain and does not establish a causal GMV lift. Attribution should therefore not be presented as proof of incremental advertising effectiveness.

### Limitations

1. Only nine city clusters are available. City-clustered inference can be fragile with so few clusters.
2. City rollout was not randomized, so differences in rollout selection may affect the estimate.
3. Parallel trends cannot be proven by non-significant pre-trend tests.
4. The placebo analysis tested one fake rollout date.
5. The scaled estimates multiply the city-day coefficient and its confidence interval by the 224 observed treated post-period city-day rows.
6. Missing city-days are not automatically inserted as zero-valued observations in the current implementation.
7. The outcome is city-level delivered GMV and order count, not restaurant-level revenue attributable exclusively to Boost.
8. Other city-specific changes during the rollout period may influence GMV.
9. With only nine city clusters, the reported cluster-robust confidence intervals and p-values should be interpreted cautiously.

### Business conclusion

The updated DiD analysis estimates a positive GMV effect of ₹4,117.62 per treated city-day and an incremental ROAS point estimate of 0.48x. However, the GMV effect is not statistically significant (p = 0.1904), and the confidence interval for incremental ROAS includes zero.

The evidence is therefore insufficient to conclude that the early Boost rollout caused an increase in GMV or generated a positive incremental return. The 3.76x seven-day and 3.12x 24-hour attributed ROAS figures describe attributed revenue under different attribution windows; they should not be used as substitutes for incremental ROAS.

A longer observation period and a stronger experimental design, ideally a randomized rollout with more treatment and control units, would improve confidence in the causal estimate.
