# Opioid surveillance and public health analytics

**2017 Virginia Governor’s Opioid Addiction Crisis Datathon · Booz Allen Hamilton**

A six-person team led by Jessica Bonnie developed a prototype for exploring geographic differences in Virginia's opioid epidemic during a two-day datathon. The project brought together public health, socioeconomic and criminal justice data to help local decision-makers investigate differences in community needs.

[Published conference abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/) · [Original team repository](https://github.com/engineerchange/va-datathon-2017) · [Jessica Bonnie's website](https://jessicabonnie.github.io/)

## Technical approach

- Harmonized locality-level data from the American Community Survey, Virginia opioid mortality and overdose records, and Virginia Department of Corrections records using FIPS codes.
- Built an interactive strategy map using Python, scikit-learn, Flask, R Shiny and Leaflet. The backend standardizes selected features and applies Ward-linkage agglomerative clustering; users could explore two to five clusters.
- Built complementary Elasticsearch/Kibana dashboards for examining geographic and temporal patterns in overdose and criminal justice data.

See the [clustering backend](shiny/python/cluster.py), [strategy map](shiny/R/strategy_map.R), and [original clustering notebook](data/clustering/Clustering.ipynb).

## Results and limitations

The 2018 conference abstract reports greater socioeconomic heterogeneity among eastern Virginia localities than western ones in a five-cluster configuration. The prototype was an exploratory decision-support tool, not a validated overdose forecasting model or a deployed real-time surveillance system. Cluster assignments depend on the selected features and preprocessing, and associations do not establish causation.

The [published abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/) contains two original dashboard illustrations and references two demonstrations: [video 1](https://vimeo.com/236131006) and [video 2](https://vimeo.com/236131182). Playback has not been verified.

### Retrospective demonstration (2026)

[Interactive browser-based strategy map (website; available after deployment)](https://jessicabonnie.github.io/files/opioid-strategy-map/) · [Standalone HTML source](portfolio/strategy-map.html)

The browser demonstration recalculates Ward clustering across five selectable socioeconomic indicators and two to six clusters. It uses the historical dataset and 2017 Census cartographic boundaries via U.S. Atlas 3.0.1. The boundary file loads from a pinned CDN URL; if unavailable, the cluster profiles and locality selector remain usable. The clustering implementation passed partition checks for all 155 supported configurations. Geographic rendering with the external boundary data has not yet been end-to-end verified.

![Five socioeconomic clusters of Virginia localities](portfolio/socioeconomic-clusters.svg)

This newly generated example illustrates the original clustering approach using three selected socioeconomic indicators in the archived `data/clustering/mergedforCluster.csv` dataset. The 133 localities are clustered into five groups using standardized poverty, household disability, and household SNAP participation values. All four displayed fields have complete values. The emergency department opioid overdose measure is excluded from clustering and summarized afterward in the original source units; averages are unweighted across localities. The group labels are arbitrary and ordered by average poverty. This example is not a reproduction of the exact published cluster configuration, a causal analysis, or a contemporary surveillance assessment. The overdose measure's denominator has not been independently verified.

Regenerate the illustration from the repository root using Python 3 (standard library only):

```bash
python3 portfolio/reproduce_clusters.py
```

The script implements Ward's minimum-variance merge criterion directly, rather than depending on historical scikit-learn versions. The 2026 analysis and documentation were prepared with AI assistance; the original team developed the 2017 prototype.

## Jessica Bonnie's role

Team lead and software contributor. The publication acknowledges Bonnie's leadership. Example contributions include [strategy-map controls](https://github.com/engineerchange/va-datathon-2017/commit/f8698a6a28b2ff3e65dade6aa8006a1bad138b55), [prioritizing opioid and socioeconomic indicators](https://github.com/engineerchange/va-datathon-2017/commit/46b5331c4ed9d38b695287af19aa04145f13cfb8), and [a jointly resolved API encoding issue](https://github.com/engineerchange/va-datathon-2017/commit/951381967d73a6184bc1bb1df7a2cd81f8e94870).

## Publication

Ordun C, Bonnie J, Byun J, Chong D, Latham R, Wei J. Developing a Prototype Opioid Surveillance System at a 2-Day Virginia Hackathon. *Online Journal of Public Health Informatics*. 2018;10(1):e6. [DOI: 10.5210/ojphi.v10i1.8321](https://doi.org/10.5210/ojphi.v10i1.8321) · [PMC6088084](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/).

## Historical application

The original software is preserved for reference. Dependencies may require updating for modern environments. The historical instructions for starting the Flask backend are:

```bash
cd shiny/python
FLASK_APP=cluster.py flask run
```

The backend serves cluster assignments to the Shiny application. This legacy setup has not been revalidated.

## Attribution

Original team: Jessica Bonnie, Richard Latham, Jung Byun, Daewoo Chong, Joshua Wei, and Catherine Ordun. This personal fork preserves the team's work and history. See the [MIT license](LICENSE). Third-party data and publication material may have separate terms.
