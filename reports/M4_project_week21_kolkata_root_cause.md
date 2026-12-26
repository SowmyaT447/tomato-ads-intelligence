# Kolkata Week 21 GMV Decline — Root-Cause Investigation

## 1. Executive summary

Kolkata recorded a significant GMV decline in dataset-relative Week 21 (24–30 August 2026), compared with Week 20.

- Week 20 GMV: ₹18,95,020
- Week 21 GMV: ₹14,98,844
- GMV decline: ₹3,96,176 (20.91%)

The primary contributor was a decline in conversion rate. Further segment analysis identified an unusually high UPI payment-failure rate among Kolkata Android app version 7.4.0 orders.

This is a strong association and a priority investigation lead, rather than proof of a confirmed software defect.

## 2. GMV driver decomposition

GMV is decomposed into sessions, conversion rate and average order value (AOV).

| Metric | Week 20 | Week 21 | Change |
|---|---:|---:|---:|
| Sessions | 19,664 | 19,382 | -1.43% |
| Delivered orders | 3,344 | 2,704 | -19.14% |
| Conversion rate | 17.01% | 13.95% | -17.96% |
| AOV | ₹566.69 | ₹554.31 | -2.19% |
| GMV | ₹18,95,020 | ₹14,98,844 | -20.91% |

Shapley decomposition of the GMV change:

| Driver | GMV contribution | Share of decline |
|---|---:|---:|
| Sessions | -₹24,474 | 6.2% |
| Conversion rate | -₹3,34,263 | 84.4% |
| AOV | -₹37,439 | 9.4% |
| **Total** | **-₹3,96,176** | **100%** |

Conversion rate is the dominant contributor to the decline.

## 3. Platform and app-version findings

Kolkata Android app version 7.4.0 recorded a 9.31% delivered-order conversion rate in Week 21, compared with:

- Android 7.3.5: 17.34%
- Android 7.4.1: 17.13%
- iOS 7.3.4: 16.63%
- Web: 17.07%

This indicates that the conversion issue is concentrated in the Android 7.4.0 segment in the observed data.

## 4. Payment-failure investigation

The order-status analysis identified a high concentration of payment failures in Android 7.4.0.

A deduplicated UPI comparison for Kolkata Week 21 showed:

| Android version | Unique UPI orders | Payment failures | Failure rate |
|---|---:|---:|---:|
| 7.3.5 | 323 | 4 | 1.24% |
| 7.4.0 | 940 | 606 | 64.47% |
| 7.4.1 | 260 | 5 | 1.92% |

The failure rate for Android 7.4.0 UPI orders is substantially higher than the other observed Android versions.

This provides a strong lead that UPI payment failures associated with Android 7.4.0 contributed to the conversion decline.

## 5. Estimated impact and assumptions

Using the 1.54% baseline UPI failure rate observed across the comparison Android versions, the estimated excess failed UPI orders on Android 7.4.0 are approximately 591.

- **Estimated excess failed orders:** approximately 591.
- **Estimated value at risk:** approximately ₹3.48 lakh.
- **Share of Kolkata's ₹3,96,176 GMV decline:** approximately 88%.

This is a counterfactual estimate, not an observed recovered-revenue amount or a causal proof. It assumes that the 1.54% comparison failure rate is a reasonable baseline for Android 7.4.0 UPI orders and that affected customers did not successfully reorder through another payment method or channel. The estimate should be validated against payment gateway logs, retry/reorder journeys and transaction-level response codes.

## 6. Likely explanation and limitations

The evidence points to a payment-related issue associated with UPI transactions on Android 7.4.0 as a likely contributor to Kolkata's Week 21 conversion decline.

However, the available analysis is observational. It does not establish that the app version caused the failures or identify the underlying technical mechanism.

Further validation is required using payment gateway logs, transaction response codes, app release and rollout records, and affected-user traces.

## 7. Recommended actions

1. Ask the payments and Android engineering teams to investigate UPI transaction failures on Android 7.4.0 in Kolkata.
2. Compare payment gateway response codes and failure reasons across app versions.
3. Verify the Android 7.4.0 rollout timeline and whether the affected transactions began after release.
4. Reproduce the UPI payment journey on Android 7.4.0 and compare it with versions 7.3.5 and 7.4.1.
5. Consider a targeted rollback or mitigation only after engineering validation.
6. Monitor conversion rate, UPI payment success rate and GMV by city, platform and app version.

## 8. Conclusion

Kolkata's Week 21 GMV decline was primarily conversion-led. The largest decomposition contribution came from conversion rate, while segment analysis identified an unusually high UPI payment-failure rate among Android 7.4.0 orders.

The estimated 591 excess failed UPI orders and approximately ₹3.48 lakh at-risk value provide a quantified investigation priority, subject to the stated assumptions. This narrows the anomaly from a broad GMV decline to a specific payment-method and app-version segment, while retaining the distinction between association and causation.
