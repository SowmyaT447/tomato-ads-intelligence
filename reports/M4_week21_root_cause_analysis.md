# M4 — Week 21 GMV Decline: Root-Cause and Segment Analysis

## 1. Business problem

Overall delivered GMV declined from ₹16,600,390 in ISO Week 20 to ₹16,482,236 in ISO Week 21, a decrease of ₹118,154 (0.71%).

The objective was to identify the underlying drivers using the GMV decomposition:

**GMV = Sessions × Conversion Rate × Average Order Value**

## 2. Overall driver decomposition

| Driver | Contribution to GMV change | Share of decline |
|---|---:|---:|
| Sessions | −₹29,606 | 25% |
| Conversion rate | −₹9,355 | 8% |
| Average order value | −₹79,193 | 67% |
| **Total** | **−₹118,154** | **100%** |

Average order value was the largest contributor to the decline, followed by sessions.

## 3. Platform-level drilldown

| Platform | Week 20 GMV | Week 21 GMV | Change |
|---|---:|---:|---:|
| Android | ₹9,390,287 | ₹9,261,058 | −₹129,229 |
| iOS | ₹5,748,926 | ₹5,743,607 | −₹5,319 |
| Web | ₹1,461,177 | ₹1,477,571 | +₹16,394 |
| **Total** | **₹16,600,390** | **₹16,482,236** | **−₹118,154** |

Android accounted for the largest decline. Web growth partially offset the Android and iOS declines.

## 4. Largest negative city-platform-app segments

| City | Platform | App version | GMV change |
|---|---|---|---:|
| Delhi | iOS | 7.3.4 | −₹83,420 |
| Pune | Android | 7.3.2 | −₹49,314 |
| Mumbai | Android | 7.3.2 | −₹46,667 |
| Chennai | iOS | 7.3.4 | −₹41,383 |
| Ahmedabad | iOS | 7.3.4 | −₹39,471 |

Delhi iOS version 7.3.4 had the largest negative segment-level GMV change. These observations identify areas for further investigation but do not establish a technical defect or causal explanation.

## 5. Reconciliation and data quality

City aliases were standardised, including Bangalore to Bengaluru, New Delhi to Delhi, Bombay to Mumbai and Calcutta to Kolkata.

The platform and segment results reconcile to the overall weekly GMV:

- Week 20: ₹16,600,390
- Week 21: ₹16,482,236

## 6. Business recommendations

1. Investigate the Android segment first because it recorded the largest aggregate GMV decline.
2. Review AOV changes, basket composition, pricing and discount patterns, since AOV accounted for approximately 67% of the overall decline.
3. Investigate Delhi iOS 7.3.4 and Pune/Mumbai Android 7.3.2 segments in more detail.
4. Monitor web performance because its GMV increase partially offset the decline elsewhere.
5. Avoid attributing the decline to an app release without additional evidence, such as release logs, crash rates, payment failures or controlled testing.

## 7. Conclusion

Week 21 GMV declined by 0.71%. The decomposition identifies AOV as the largest contributor, while the platform drilldown identifies Android as the largest negative platform contributor. The findings provide clear investigation priorities, but the available data support descriptive conclusions rather than a definitive causal explanation.