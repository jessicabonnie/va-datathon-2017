# Opioid surveillance and public health analytics

**2017 Virginia Governor’s Opioid Addiction Crisis Datathon · Booz Allen Hamilton**

A six-person team led by Jessica Bonnie developed a prototype for exploring geographic differences in Virginia's opioid epidemic during a two-day datathon. The project brought together public health, socioeconomic and criminal justice data to help local decision-makers investigate differences in community needs.

[Published conference abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/) · [Original team repository](https://github.com/engineerchange/va-datathon-2017) · [Jessica Bonnie's website](https://jessicabonnie.github.io/)

## Technical approach

- Harmonized locality-level data from the American Community Survey, Virginia opioid mortality and overdose records, and Virginia Department of Corrections records using FIPS codes.
- Built an interactive strategy map using Python, scikit-learn, Flask, R Shiny and Leaflet. The backend standardizes selected features and applies Ward-linkage agglomerative clustering; the original interface allowed 1–12 clusters; the publication discusses a five-cluster configuration.
- Built complementary Elasticsearch/Kibana dashboards for examining geographic and temporal patterns in overdose and criminal justice data.

See the [clustering backend](shiny/python/cluster.py), [strategy map](shiny/R/strategy_map.R), and [original clustering notebook](data/clustering/Clustering.ipynb).

## Results and limitations

The 2018 conference abstract reports greater socioeconomic heterogeneity among eastern Virginia localities than western ones in a five-cluster configuration. The prototype was an exploratory decision-support tool, not a validated overdose forecasting model or a deployed real-time surveillance system. Cluster assignments depend on the selected features and preprocessing, and associations do not establish causation.

The [published abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6088084/) contains two original dashboard illustrations and references two demonstrations: [video 1](https://vimeo.com/236131006) and [video 2](https://vimeo.com/236131182). Playback has not been verified.

### Retrospective demonstration (2026; exploratory)

An AI coding agent generated the browser reimplementation, analysis, visualization, and initial portfolio text under Jessica Bonnie's direction in December 2026. These are not original team deliverables or the published results. Jessica Bonnie's independent review and a comprehensive accessibility audit remain outstanding.

[Interactive demonstration (website; deployment may lag)](https://jessicabonnie.github.io/projects/opioid-strategy-map/) · [Canonical HTML source](portfolio/strategy-map.html) · [Data and methods audit](portfolio/AUDIT.md)

![Illustrative socioeconomic profiles of five groups of Virginia localities](portfolio/socioeconomic-clusters.svg)

The demo uses an explicit set of socioeconomic fields from the archived 2015-era dataset. It groups 133 localities using Ward linkage on standardized values. Five groups and the default three variables are illustrative, not statistically selected; group labels and colors change meaning between configurations. Locality averages are unweighted. The historical overdose outcome has been removed from the public demonstration while its exact export definitions are investigated. The original data are unchanged.

The actual browser clustering function agreed with an independent Ward distance-update implementation on exact partition membership in all 155 supported configurations. Re-run the regression test with `node portfolio/test-strategy-map.cjs`. This verifies computation, not clinical or statistical validity. The default also agrees with scikit-learn 1.8.0; 150 of 155 configurations agree exactly, with differences in the tie-sensitive SNAP-only cases. See the audit for details. The [2017 Virginia Census boundaries](portfolio/virginia-2017-albers.json) are bundled in the standalone HTML, with all 133 locality IDs verified and desktop/mobile Chromium tests passing offline. The locality list and summaries remain available if geometry cannot render.

To regenerate the figure with Python 3 (standard library only):

```bash
python3 portfolio/reproduce_clusters.py
```

The demo and SVG in the website are published snapshots of this fork, not independent sources. See the audit for data provenance, limitations and publication instructions.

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
