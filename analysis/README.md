

# Tomato Ads — Incrementality Analysis

## 1. Overview

This analysis estimates the incremental impact of the early rollout of Tomato Ads Boost using a Difference-in-Differences (DiD) approach.

The objective is to understand whether cities that received Boost earlier experienced additional growth in delivered GMV and delivered orders compared with cities that received the rollout later.

This analysis complements attributed advertising metrics by estimating the change associated with the rollout, rather than treating all attributed revenue as incremental revenue.

## 2. Treatment and Control Groups

The analysis divides the nine cities into two groups:

**Treatment group — Early rollout**
- Bengaluru
- Hyderabad
- Pune
- Chennai

**Control group — Later rollout**
- Ahmedabad
- Delhi
- Jaipur
- Kolkata
- Mumbai

**Rollout date:** 1 June 2026

## 3. Analysis Period

| Period | Dates |
|---|---|
| Pre-rollout | 6 April – 31 May 2026 |
| Post-rollout | 1 June – 26 July 2026 |

The dataset contains 1,008 city-day observations across nine cities.

The post-rollout treatment group contains 224 observed city-day rows, representing four early-rollout cities across 56 days.

## 4. Data Sources

The analysis uses the DuckDB database:

`database/tomato_ads.duckdb`

Relevant tables:

| Table | Purpose |
|---|---|
| `fact_orders` | Delivered order and GMV information |
| `fact_ad_click