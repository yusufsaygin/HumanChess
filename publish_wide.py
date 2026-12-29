"""Build release stats in a private working directory, using the original training split."""
from collections import defaultdict,Counter
from pathlib import Path
import sys,json
from fit_mates import fit,TYPES,parse
import build_stats as bs

def decisions(data,rows):
    for key,label in [('first','first'),('equivalent','hit')]:
        groups=data[key]={}
        for r in rows:
            bs.add(groups,f"{r['mode']}:{r['rating']//200*200}",r[label])
        model,metrics=bs.train([dict(r,hit=r[label]) for r in rows])
        print(key,metrics,flush=True)
        data[key+'Model'],data[key+'Metrics']=model,metrics
    data['meta']['positions']=len(rows)

def records(*paths):
    for path in paths:
        with open(path) as f:
            yield from map(json.loads,f)

def mate_models(old):
    by=defaultdict(list)
    for path in [old/'verified.local',Path('extra_verified.local')]:
        with path.open() as f:
            for line in f:
                row=parse(line)
                by[row[0]].append(row)
    models={d:fit(by.pop(d)) for d in [2,3,4]}
    models[1]=fit(list(records('ones.local')))
    Path('fits.local').write_text(json.dumps(dict(types=TYPES,models=models)))

def chesscom(old):
    first=json.loads((old/'ccbook.local').read_text())['counts']
    second=json.loads(Path('counts.local').read_text())
    counts=Counter(first)+Counter(second)
    data=dict(meta=dict(games=sum(counts.values()),min_bucket=30,depth=8,lines=5,margin_cp=20,
                        sources={'adityajha1504':first,'leandrocouto':second}),
              counts=counts,book=json.loads(Path('openings.local').read_text()),
              mates=json.loads(Path('fits.local').read_text()))
    rows=list(records(old/'labels.local','supplemental/labels.local'))
    assert sum(1 for _ in open(old/'tasks.local'))+sum(1 for _ in open('supplemental/tasks.local'))==len(rows)
    decisions(data,rows)
    Path('chesscom.json').write_text(json.dumps(data,separators=(',',':'))+'\n')

def lichess(root):
    keys='legal k ply check rating mode fold first hit'.split()
    data=json.loads((root/'human_stats.json').read_text())['platforms']['Lichess']
    rows=[dict(zip(keys,r,strict=True)) for r in records(root/'decisions.jsonl')]
    rows=rows[:12000]+list(records('lichess/labels.local'))
    assert len(rows)==12000+sum(1 for _ in open('lichess/tasks.local'))
    data['meta']['extra_source']='Lichess CC0 2025-01, low ratings and Classical'
    decisions(data,rows)
    Path('human_stats.json').write_text(json.dumps({'platforms':{'Lichess':data}},separators=(',',':')))
    Path('decisions.jsonl').write_text(''.join(json.dumps([r[k] for k in keys],separators=(',',':'))+'\n' for r in rows))

if __name__=='__main__':
    {'chesscom':chesscom,'lichess':lichess,'mate_models':mate_models}[sys.argv[1]](Path(sys.argv[2]))
