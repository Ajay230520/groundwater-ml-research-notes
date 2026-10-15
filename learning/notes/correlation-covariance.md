# Lesson Notes: Covariance, Pearson Correlation and pandas

**Status:** Lesson delivered; quiz not yet submitted.

Covariance describes whether deviations from means tend to move together. Pearson correlation is a standardized linear association from −1 to +1. Correlation does not imply causation; near-zero correlation can still coexist with a nonlinear relationship.

## Fictional worked data

| Observation | Rainfall (mm) | Groundwater depth (m below ground) |
|---|---:|---:|
| 1 | 0 | 8 |
| 2 | 10 | 7 |
| 3 | 20 | 6 |
| 4 | 30 | 5 |

Means: rainfall = 15 mm; depth = 6.5 m. Cross-products of deviations are −22.5, −2.5, −2.5 and −22.5; sum = −50. Population covariance = −50/4 = −12.5. Sample covariance = −50/3 ≈ −16.67. Sample SDs are sqrt(500/3) ≈ 12.91 and sqrt(5/3) ≈ 1.29. Pearson r = −1 for this deliberately perfect descending line.

## Runnable Python

    import pandas as pd
    data = {
        "rainfall_mm": [0, 10, 20, 30],
        "groundwater_depth_m": [8, 7, 6, 5],
    }
    df = pd.DataFrame(data)
    print(df.mean())
    print(df.cov())
    print(df.corr())

Pandas .cov() uses sample covariance; .corr() defaults to Pearson correlation.

## Research relevance

Explore lagged rainfall and seasonal effects; inspect wells and periods individually where appropriate; do not remove features automatically because they are correlated. Neither correlation nor SHAP proves physical causality. This example is fictional, not a real groundwater finding.

## Quiz

1. Interpret r = +0.9.
2. What does negative covariance mean?
3. Mean rainfall is 10 mm and an observation is 16 mm. What is its deviation?
4. Interpret r = −1.
5. What can and cannot be concluded from r = −0.75 between rainfall and groundwater depth?

Answers have not yet been received.
