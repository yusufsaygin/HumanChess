import json,sys
from pathlib import Path
import build_stats as bs

def measure(limit,workers):
    bs.DEPTH=8
    command=['node',str(next(bs.ROOT.glob('stockfish*single*.js')))]
    tasks=(json.loads(s) for s in open('tasks.local'))
    with open('labels.local','w') as f:
        for row in bs.analyse_all(bs.itertools.islice(tasks,limit),command,workers):
            print(json.dumps(row),file=f,flush=True)

def publish(limit):
    data=json.load(open('scan.local'))
    rows=[json.loads(s) for s in open('labels.local')][:limit]
    assert len(rows)==limit
    data['meta']=dict(games=data.pop('games'),positions=len(rows),min_bucket=30,depth=8,lines=5,margin_cp=20,
        source='Lichess CC0 2024-01',prefix_bytes=209715200,sha256='123bed06c1d858594bab87cd9640fa91c53163fd56ce20141fba280de408e9ec')
    for key,label in [('first','first'),('equivalent','hit')]:
        groups=data[key]={}
        for r in rows:
            bs.add(groups,f"{r['mode']}:{r['rating']//200*200}",r[label])
        data[key+'Model'],data[key+'Metrics']=bs.train([dict(r,hit=r[label]) for r in rows])
        print(key,data[key+'Metrics'])
    keys=['legal','k','ply','check','rating','mode','fold','first','hit']
    Path('decisions.jsonl').write_text(''.join(json.dumps([r[k] for k in keys],separators=(',',':'))+'\n' for r in rows))
    Path('human_stats.json').write_text(json.dumps({'platforms':{'Lichess':data}},separators=(',',':')))
if __name__=='__main__':
    if sys.argv[1]=='measure':
        measure(int(sys.argv[2]),6)
    else:
        publish(int(sys.argv[2]))
