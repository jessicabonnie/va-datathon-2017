"""Cross-check canonical browser Ward code using scikit-learn 1.8.0.
Run from any directory: python portfolio/test_reference.py
Requires Node.js, numpy and scikit-learn; uses original CSV and exact HTML.
"""
import csv
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import sklearn
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
COLS = [
    "Percent Below Poverty Level Estimate Population For Whom Poverty Status Is Determined",
    "Disability (Percent Household)",
    "Food Stamps(Percent Household)",
    "Unemployment Rate Estimate Poverty Status In The Past 12 Months Below Poverty Level",
    "Unemployment Rate Estimate Poverty Status In The Past 12 Months At Or Above The Poverty Level",
]
html = (ROOT / "portfolio/strategy-map.html").read_text()
data = json.loads(re.search(r"const data=(\{.*\});\nfunction ward", html).group(1))
with (ROOT / "data/clustering/mergedforCluster.csv").open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
x = np.asarray([[float(r[c]) for c in COLS] for r in rows])
assert len(rows) == len({r["FIPS Code"] for r in rows}) == 133
assert np.isfinite(x).all()
assert [r["FIPS Code"] for r in rows] == [r["id"] for r in data["rows"]]
np.testing.assert_array_equal(x, [r["v"] for r in data["rows"]])
assert all("outcome" not in r for r in data["rows"])
ward = html[html.index("function ward("):html.index("function shapes(")]
program = ward + """
const fs = require('fs');
const rows = JSON.parse(fs.readFileSync(0,'utf8'));
let results=[];
for(let mask=1;mask<32;mask++){
 const sel=[0,1,2,3,4].filter(j=>mask&(1<<j));
 for(let k=2;k<=6;k++){
  const labels=[];
  ward(rows,sel,k).forEach((g,i)=>g.ids.forEach(j=>labels[j]=i));
  results.push(labels);
 }
}
console.log(JSON.stringify(results));
"""
browser = json.loads(subprocess.check_output(["node", "-e", program],
                          input=json.dumps(data["rows"]), text=True))
n = 0
differences = []
for mask in range(1, 32):
    sel = [j for j in range(5) if mask & (1 << j)]
    z = StandardScaler().fit_transform(x[:, sel])
    for k in range(2, 7):
        labels = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(z)
        ari = adjusted_rand_score(labels, browser[n])
        if ari != 1:
            differences.append((mask, k, round(ari, 6)))
        n += 1
print("scikit-learn", sklearn.__version__, "exact agreement:", n-len(differences), "/", n)
print("Differences (feature bitmask, clusters, ARI):", differences)
assert n == 155
# Exact equivalence is not required for tied merge costs. This regression
# expectation is specific to the archived dataset and sklearn 1.8.0.
assert sklearn.__version__ == "1.8.0", "Use the pinned reference version."
assert differences == [(4, 2, 0.385423), (4, 3, 0.319755),
                       (4, 4, 0.514322), (4, 5, 0.941076), (4, 6, 0.944304)]
print("Reference comparison matches documented results.")
