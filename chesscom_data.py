"""Build anonymous Chess.com aggregates from the pinned Kaggle CSV."""
import csv,hashlib,json,re,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path
import build_stats as bs
from fit_mates import parse,fit,TYPES

def games(path):
    with open(path,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='a07b8530c107bc9088460ba636586fba63bcafef367053614b0a10b4ad8987d7'
    seen=set()
    with open(path,encoding='utf8') as f:
        for r in csv.DictReader(f):
            if r['rated']!='True' or r['rules']!='chess' or r['time_class'] not in ('blitz','rapid','bullet'):
                continue
            pgn=r['pgn']
            link=re.search(r'\[Link ".*/(\d+)"\]',pgn)
            if not link or link[1] in seen or '[FEN ' in pgn or 'abandoned' in pgn.lower() or 'Title "BOT"' in pgn:
                continue
            text=pgn.split('\n\n')[-1]
            moves=re.sub(r'\{[^}]*\}|\d+\.+|1-0|0-1|1/2-1/2|\*',' ',text).split()
            clocks=re.findall(r'\[%clk (\d+):(\d+):([\d.]+)\]',text)
            if not moves or len(moves)!=len(clocks):
                continue
            seen.add(link[1])
            digest=hashlib.sha256(link[1].encode()).digest()
            yield digest,r,moves,clocks

def extract(path,scanner,multi=False):
    book=defaultdict(Counter)
    batch=[]
    counts=Counter()
    with open('unused.local' if multi else 'tasks.local','w') as tasks,open('multi.local' if multi else 'ccmates.local','w') as out:
        def flush():
            data=''.join(f'{i} -1 '+ ' '.join(m)+'\n' for i,r,m,t in batch)
            results=subprocess.check_output([scanner],input=data,text=True).splitlines()
            for (i,r,m,t),result in zip(batch,results,strict=True):
                if result=='error':
                    continue
                mode=r['time_class']
                counts[mode]+=1
                ratings=[int(r[s+'_rating']) for s in ('white','black')]
                for j,move in enumerate(m[:10]):
                    book[f'{mode}:{ratings[j%2]//200*200}|'+ ' '.join(m[:j])][move]+=1
                for decision in result.rstrip(';').split(';') if result else []:
                    p,fen,played,mates,n,c=decision.split('|')
                    j=int(p)
                    player=r[('white' if j%2==0 else 'black')+'_username'].lower()
                    fold=hashlib.sha256(player.encode()).digest()[0]%5
                    rating=ratings[j%2]
                    if j==i and not mates:
                        print(json.dumps([fen,played,j,rating,mode,fold]),file=tasks)
                    if mates or j!=i:
                        a,b,s=map(float,t[j-2])
                        print(1 if mates else 0,rating,mode,fold,int(a*3600+b*60+s<=10),n,c,fen,played,mates or '-',sep='|',file=out)
            batch.clear()
        for digest,r,m,t in sorted(games(path),key=lambda g:g[0]):
            batch.append((-1 if multi else int.from_bytes(digest[8:16],'big')%len(m),r,m,t))
            if len(batch)>=1000:
                flush()
        if batch:
            flush()
    print(counts)
    if multi:return
    Path('ccbook.local').write_text(json.dumps(dict(counts=counts,book={k:[sum(v.values()),v.most_common(4)] for k,v in book.items() if sum(v.values())>=30})))

if __name__=='__main__' and sys.argv[1] in ('extract','multi'):
    extract(*sys.argv[2:],multi=sys.argv[1]=='multi')

def publish():
    data=json.loads(Path('ccbook.local').read_text())
    rows=[json.loads(l) for l in Path('labels.local').read_text().splitlines()]
    assert len(rows)==12000
    data['meta']=dict(games=sum(data['counts'].values()),positions=len(rows),min_bucket=30,
                      depth=8,lines=5,margin_cp=20,source='adityajha1504/chesscom-user-games-60000-games')
    for key,label in [('first','first'),('equivalent','hit')]:
        groups=data[key]={}
        for r in rows:
            bs.add(groups,f"{r['mode']}:{r['rating']//200*200}",r[label])
        data[key+'Model'],data[key+'Metrics']=bs.train([dict(r,hit=r[label]) for r in rows])
        print(key,data[key+'Metrics'])
    by=defaultdict(list)
    for path in ['ccmates.local','verified.local']:
        with open(path) as f:
            for line in f:
                row=parse(line)
                by[row[0]].append(row)
    assert set(by)=={1,2,3,4}
    data['mates']=dict(types=TYPES,models={d:fit(by[d]) for d in range(1,5)})
    Path('chesscom.json').write_text(json.dumps(data,separators=(',',':'))+'\n')

if __name__=='__main__' and sys.argv[1]=='publish':
    publish()
