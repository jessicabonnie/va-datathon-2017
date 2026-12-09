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

**Additional raw-export verification (2026-12-09):** [DeathsOpioid-Dashboard-Dataset-View.csv](../data/VDH_dashboards/DeathsOpioid-Dashboard-Dataset-View.csv) contains 133 distinct locality rows for 2015 ED Opioid Overdose. Every raw Rate value matches the annual aggregate and merged dataset. In the raw export, 110 case-count displays are positive numeric values, nine are zero, and 14 are suppressed (`*`) even though numeric rates are present. The nine rate zeros correspond to displayed count zeros. Do not reverse-calculate or disclose suppressed counts or publish locality-specific rate comparisons. The archived statewide count/rate pair (7,354 / 87.7) is consistent with a population denominator near 8.39 million; the June 2017 dashboard screenshot shows a slightly different statewide pair (7,326 / 87.4), suggesting a different extraction/revision. The [April 2019 VDH presentation, p. 13](https://www.vdh.virginia.gov/content/uploads/sites/76/2019/05/ACHDHE-Presentation-April-2019-Kiser.pdf#page=13) explicitly documents the per-100,000-resident convention and suppression of counts 1–4. The exact 2015 export vintage, ED case definition, population vintage and suppression handling remain unconfirmed. Keep the outcome omitted from the public demo; a request for historical metadata may be sent to the VDH's publicly listed overdose@vdh.virginia.gov contact.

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

Sensitivity is not a stability estimate under resampling, and does not establish that clusters are natural or scientifically useful. On December 9, 2026, the actual JavaScript function extracted from the revised canonical HTML agreed with the independent Lance–Williams implementation on exact cluster membership (ignoring labels) in all 155 supported configurations. Partition checks also confirmed nonempty groups and one assignment per locality. These are computational checks, not scientific validation. The equivalent regression test is committed as `portfolio/test-strategy-map.cjs` (run `node portfolio/test-strategy-map.cjs`); the exact committed Node harness (blob `be09631a7b94cdc8a0d774887d4077db1fc5c4ff`) passed locally against a reconstructed, Git-blob-verified copy of the canonical HTML. No causal inference, prediction validation, or policy-effectiveness evaluation has been performed.

### Maintained reference-library comparison

Using scikit-learn 1.8.0 (`StandardScaler`, `AgglomerativeClustering(linkage='ward')`) and the five exact archived input columns, local comparison of the actual JavaScript function found **150/155** exact partitions. The only disagreements are SNAP-only configurations; the 133 values have 96 distinct values and 66 observations occur at repeated values (29 repeated-value groups). This is consistent with tie sensitivity and numerical ordering; a specific first divergent merge has not been established. Do not claim all configurations match scikit-learn. The default partition matches exactly. The following ARIs compare the browser and library solutions, not the sensitivity comparisons in the previous table.

| SNAP only: groups | ARI |
|---:|---:|
| 2 | 0.385423 |
| 3 | 0.319755 |
| 4 | 0.514322 |
| 5 | 0.941076 |
| 6 | 0.944304 |

The standalone [reference test](test_reference.py) checks data alignment against the full archived CSV and compares all 155 configurations. Exact tie-dependent results can be platform-sensitive; its assertions document the observed scikit-learn 1.8.0 baseline, not a general theorem about Ward clustering.

### Local reproduction and browser tests

The exact committed Python script (blob `950911bd54ccd7d9a42b71c0848710c5230c945c`) executed locally using a CSV projection containing the FIPS and five used socioeconomic columns, transferred from the archived CSV and checked against the HTML input. It reproduced the published SVG exactly (blob `98e6e50d42850341943ce597adbbfec2570f2b65`). The Node harness passed. Chromium smoke tests at 1280px and 390px verified recalculation, reset, empty-selection handling, locality selection, keyboard interaction with synthetic polygons, no document horizontal overflow, and request-failure fallback. Two defects were fixed (empty table sections accumulated on recalculation; SVG fallback was not hidden). Revised canonical HTML blob `0acc89ce6973374acf054cd404f99e1836ffa36c` passed those smoke tests. [Browser test](test_browser.py) uses artificial polygons, not actual geographic coverage; this is not a comprehensive accessibility audit. The [full-checkout validation workflow](https://github.com/jessicabonnie/va-datathon-2017/actions/runs/48394173090) passed figure reproduction, Node/reference clustering comparisons, browser smoke tests and historical boundary extraction. The generated ZIP artifact was downloaded and its SHA-256 matched the GitHub artifact digest. Subsequently the actual geography was tested at 1280px and 390px, with 133 interactive polygons and no page errors or document overflow. The final bundled HTML (blob `aff53986197003dfd3cff4b9f7339247dafd5cdd`, including the independently added legend) passed the same offline Chromium interactions and an invalid-geometry fallback test with zero network requests. The committed browser test now checks embedded-vendored geometry identity, actual coverage and offline rendering.

## Responsible interpretation

Locality aggregates cannot establish individual behavior. Differences in healthcare access, reporting practices, denominators, uncertainty, and locality population size can affect comparisons. Socioeconomic indicators do not justify criminality assumptions, punitive targeting, or resource allocation by cluster membership. Further community-informed evidence is required.

## Publication and maintenance

- Original publication: [Ordun et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/), with original dashboard screenshots. Link to publication rather than copying its noncommercially licensed images without checking reuse rights.
- Canonical retrospective sources are in this fork's portfolio/ directory. Website assets should be copied verbatim from the same verified fork commit, not edited separately. The site case-study text is a separate presentation. Compare the two HTML/SVG blobs after copying.
- The 2017 geographic boundaries are from pinned [U.S. Atlas 3.0.1](https://github.com/topojson/us-atlas); [the extracted Virginia TopoJSON](virginia-2017-albers.json) contains 133 geometries and 411 arcs, with exactly the 133 archived FIPS codes. Its SHA-256 is `dd75c85032c7dbed11de3d299ede70c26260efdfce808ede3b1eca355f596e85`; the full source SHA-256 is `a674dfa31b625e92635f32684a61ae135b05a91507f17f2d5164833237fecf46`. Upstream redistribution notice is retained in [US-ATLAS-LICENSE.txt](US-ATLAS-LICENSE.txt) and in the HTML. The embedded subset is available without network access, and the locality list and summary table provide a fallback. The final live Pages deployment must be confirmed separately from the local browser results.
- Remaining: confirm the latest offline-build CI and Pages deployment; complete comprehensive accessibility testing; obtain exact historical data dictionary and original image reuse rights; confirm personal contributions and approve application samples.
