# Retrospective data and methods audit

**Status (2026-12-09):** exploratory, agent-generated portfolio restoration; not a clinical or policy tool. Original 2017 code/data are preserved. The original team project and 2018 conference abstract are distinct from the new AI-generated analysis. Jessica Bonnie's personal review of the new code/results remains outstanding.

## Input fields and lineage

The browser uses the following literal fields from [mergedforCluster.csv](../data/clustering/mergedforCluster.csv), in this order:

| Display label | Exact archived field |
|---|---|
| Poverty | `Percent Below Poverty Level Estimate Population For Whom Poverty Status Is Determined` |
| Household disability | `Disability (Percent Household)` |
| SNAP participation | `Food Stamps(Percent Household)` |
| Unemployment (below poverty level) | `Unemployment Rate Estimate Poverty Status In The Past 12 Months Below Poverty Level` |
| Unemployment (at or above poverty level) | `Unemployment Rate Estimate Poverty Status In The Past 12 Months At Or Above The Poverty Level` |

Source: [Clustering.ipynb](../data/clustering/Clustering.ipynb) merges reduced 2015 features with [FIPSbyOutcome.csv](../data/clustering/FIPSbyOutcome.csv). There are 133 distinct FIPS codes and no missing or nonfinite values in the selected fields. All values in the browser's embedded socioeconomic data were compared against the archived CSV. No imputation was performed. Exact ACS survey period, tables and margins of error are not fully documented by the archived pipeline.

### Known archival schema defects

- `Poverty Status (Last 12 months)` equals the selected **below-poverty unemployment** field in all 133 records, not the distinct Census poverty field (132 of 133 values differ; Pearson r = 0.098). This is a probable mislabel. It is not used by the new demonstration.
- `Disability (Percent Household)` equals `Percent Estimate Disability Status With One Or More People With A Disability` across all 133 rows.
- `Food Stamps(Percent Household)` equals `Percent Households Receiving Food Stamps/SNAP Estimate Households` across all 133 rows.
- Duplicate columns would overweight a feature if simultaneously used in Euclidean clustering. The allowlisted demo uses one column per concept. Do not silently change original data.

## Historical overdose variable (withheld from public demo)

All 133 values of `ED Opioid Overdose` exactly match the 2015 entries of [RateofODperCounty.csv](../data/VDH_dashboards/RateofODperCounty.csv), including nine source zeros. The [aggregation notebook](../data/VDH_dashboards/VDH_groupoby.ipynb) shows averaging the Rate field by year, FIPS and type; the original numerator/denominator and suppression rules have not been traced to an exact data dictionary. A contemporaneous [VDH presentation dated June 29, 2017, p. 9](https://www.dhp.virginia.gov/taskforce/minutes/20170621/ComprehensiveHarmReductioninVirginia.pdf#page=9) depicts the 2015 Virginia opioid indicators dashboard and a per-100,000-resident rate convention. A [later state presentation](https://townhall.virginia.gov/l/GetFile.cfm?File=Meeting%5C59%5C29004%5CAgenda_DHP_29004_v2.pdf#page=31) corroborates the denominator for that dashboard. This is supporting evidence, not proof of the exact export definition. The current VDH ED dashboard uses rates per 10,000 ED visits, so current definitions must not be back-applied. Do not treat zero as a confirmed absence of events.

The earlier retrospective comparison was misleading if read as a robust group-level difference: the fourth default group has the highest unweighted mean (113.82) but lowest median (74.35); its maximum is 558.5 and omitting that observation as a sensitivity check gives mean 98.49. No data were removed from the archival dataset. These are descriptive source-unit values, not estimates of individual risk or a pooled population rate. The public demonstration now omits the outcome entirely.

## Feature and cluster sensitivity

Default three-feature Pearson correlations: poverty–SNAP 0.774; poverty–disability 0.502; disability–SNAP 0.699. Standardization equalizes marginal variance but does not remove correlation. The five-group setting is illustrative, not selected or optimized. An independent Lance–Williams Ward update calculation matched the default cluster sizes and means from the centroid implementation. Adjusted Rand index (ARI) measures partition agreement with the default, without assuming labels match.

| Alternative configuration | ARI vs default |
|---|---:|
| Without poverty | 0.499 |
| Without disability | 0.367 |
| Without SNAP | 0.605 |
| All five features | 0.381 |
| Four groups | 0.789 |
| Six groups | 0.942 |

Sensitivity is not a stability estimate under resampling, and does not establish that clusters are natural or scientifically useful. On December 9, 2026, the actual JavaScript function extracted from the revised canonical HTML agreed with the independent Lance–Williams implementation on exact cluster membership (ignoring labels) in all 155 supported configurations. Partition checks also confirmed nonempty groups and one assignment per locality. These are computational checks, not scientific validation. The equivalent regression test is committed as `portfolio/test-strategy-map.cjs` (run `node portfolio/test-strategy-map.cjs`); the committed Node harness itself has not been executed in a local checkout. No causal inference, prediction validation, or policy-effectiveness evaluation has been performed.

## Responsible interpretation

Locality aggregates cannot establish individual behavior. Differences in healthcare access, reporting practices, denominators, uncertainty, and locality population size can affect comparisons. Socioeconomic indicators do not justify criminality assumptions, punitive targeting, or resource allocation by cluster membership. Further community-informed evidence is required.

## Publication and maintenance

- Original publication: [Ordun et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/), with original dashboard screenshots. Link to publication rather than copying its noncommercially licensed images without checking reuse rights.
- Canonical retrospective sources are in this fork's portfolio/ directory. Website assets should be copied verbatim from the same verified fork commit, not edited separately. The site case-study text is a separate presentation. Compare the two HTML/SVG blobs after copying.
- The 2017 geographic boundaries are from pinned [U.S. Atlas 3.0.1](https://github.com/topojson/us-atlas); CDN availability and actual browser rendering remain unverified. Locality list and summary table provide a fallback. Geographic coverage must be checked before claiming a successful map deployment.
- Remaining: execute the committed Node test and Python regeneration in a local checkout; compare against a maintained reference library; verify browser controls, geographic coverage, mobile and accessibility; obtain exact historical data dictionary and original image reuse rights; confirm personal contributions and approve application samples.
