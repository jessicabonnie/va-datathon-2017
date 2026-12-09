"""Retrospective demonstration of the original Ward clustering workflow.
Run from repository root: python3 portfolio/reproduce_clusters.py
Only Python standard library required.
"""
import csv
import math
from html import escape
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    'Percent Below Poverty Level Estimate Population For Whom Poverty Status Is Determined',
    'Disability (Percent Household)',
    'Food Stamps(Percent Household)',
    'ED Opioid Overdose',
)


def cluster(values, k=5):
    if len(values) < k or not all(math.isfinite(v) for row in values for v in row):
        raise ValueError('Expected complete, finite data and at least k localities.')
    mu = [mean(col) for col in zip(*values)]
    sd = [pstdev(col) or 1 for col in zip(*values)]
    groups = [([i], [(v[j]-mu[j])/sd[j] for j in range(3)]) for i, v in enumerate(values)]
    while len(groups) > k:
        best = (float('inf'), 0, 1)
        for i, (a, x) in enumerate(groups):
            for j in range(i+1, len(groups)):
                b, y = groups[j]
                cost = len(a)*len(b)/(len(a)+len(b))*sum((p-q)**2 for p,q in zip(x,y))
                if cost < best[0]:
                    best = cost, i, j
        _, i, j = best
        a,x = groups[i]; b,y = groups[j]
        m,n = len(a),len(b)
        groups[i] = (a+b, [(m*p+n*q)/(m+n) for p,q in zip(x,y)])
        groups.pop(j)
    groups.sort(key=lambda g:g[1][0])
    return [(len(ids), [mean(values[i][j] for i in ids) for j in range(4)], center) for ids,center in groups]


def render(stats):
    n=sum(s[0] for s in stats)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="465" viewBox="0 0 980 465" role="img" aria-labelledby="title desc">',
           '<title id="title">Five socioeconomic clusters of Virginia localities</title>',
           '<desc id="desc">Historical data, retrospective cluster means and a held-out emergency department opioid overdose measure.</desc>',
           '<rect width="100%" height="100%" fill="white"/><g font-family="Arial, Helvetica, sans-serif" fill="#172b42">']
    def text(x,y,s,style=''):
        parts.append(f'<text x="{x}" y="{y}" {style}>{escape(str(s))}</text>')
    def rect(x,y,w,h,color,r=3):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
    text(30,39,'Five socioeconomic clusters of Virginia localities','font-size="26" font-weight="bold"')
    text(30,65,f'Retrospective analysis of archived datathon data · {n} localities · Ward linkage','font-size="15" fill="#536477"')
    hdr='font-size="13" font-weight="bold"'
    text(48,103,'Group',hdr); text(140,103,'Localities',hdr)
    for j,s in enumerate(['Poverty (%)','Disability (%)','SNAP (%)']):
        text(280+150*j,103,s,hdr+' text-anchor="middle"')
    text(805,91,'ED opioid overdose',hdr+' text-anchor="middle"')
    text(805,108,'Mean, source units','font-size="12" fill="#536477" text-anchor="middle"')
    for i,(count,means,z) in enumerate(stats):
        y=120+49*i
        rect(30,y,920,43,'#f4f7fa' if i%2 else '#fafbfd')
        text(48,y+27,f'Group {i+1}','font-size="15" font-weight="bold"')
        text(168,y+27,count,'font-size="15" text-anchor="middle"')
        for j,v in enumerate(z):
            t=min(1,abs(v)/2.2); target=(36,115,166) if v<0 else (185,83,29)
            rgb=','.join(str(round(245+(c-245)*t)) for c in target)
            rect(218+j*150,y+3,124,37,f'rgb({rgb})')
            color='white' if t>.62 else '#172b42'
            text(280+j*150,y+27,f'{means[j]:.1f}',f'font-size="15" font-weight="bold" text-anchor="middle" fill="{color}"')
        mx=max(g[1][3] for g in stats) or 1
        rect(720,y+17,max(1,125*means[3]/mx),9,'#657e95',4)
        text(925,y+27,f'{means[3]:.1f}','font-size="15" text-anchor="end"')
    note='font-size="13" fill="#536477"'
    text(30,385,'Cell colors indicate cluster means relative to the full dataset: blue = lower, orange = higher.',note)
    text(30,407,'Overdose was not used in clustering; the source measure is descriptive, not a validated risk estimate.',note)
    text(30,429,'Groups are ordered by mean poverty. This is not a reproduction of the exact published cluster configuration.',note)
    parts.append('</g></svg>')
    return '\n'.join(parts)+'\n'


def main():
    with (ROOT/'data/clustering/mergedforCluster.csv').open(newline='',encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    if len({r['FIPS Code'] for r in rows}) != len(rows):
        raise ValueError('Expected unique FIPS codes.')
    values=[[float(r[col]) for col in FIELDS] for r in rows]
    stats=cluster(values)
    (ROOT/'portfolio/socioeconomic-clusters.svg').write_text(render(stats),encoding='utf-8')
    for i,(n,means,z) in enumerate(stats,1):
        print(i,n,*[round(v,3) for v in means])

if __name__=='__main__':
    main()
