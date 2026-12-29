"""Scan the January 2024 Lichess standard archive prefix. Run from repo root."""
import hashlib, re, subprocess, json, sys
from collections import Counter, defaultdict
from build_stats import open_pgn, eligible, game_mode, add

def games(path):
    seen=set()
    with open_pgn(path) as f:
        h={}
        for line in f:
            if not line.endswith("\n"):
                break
            if line.startswith('['):
                key, val=line.rstrip()[1:-2].split(' "',1)
                h[key]=val
            elif line.startswith('1. ') and line.endswith('\n'):
                site=h['Site']
                if eligible(h) and site not in seen and h['White']!=h['Black']:
                    seen.add(site)
                    yield h,line
                h={}

def extract(path, limit, scanner):
    with open(path,'rb') as raw:
        if hashlib.file_digest(raw,'sha256').hexdigest()!='123bed06c1d858594bab87cd9640fa91c53163fd56ce20141fba280de408e9ec':
            raise ValueError('Expected January 2024 prefix, see README')
    groups=defaultdict(dict)
    book=defaultdict(Counter)
    tasks=open('tasks.local','w')
    batch=[]
    games_used=0
    for h,line in games(path):
        moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if not moves or len(moves)!=line.count('[%clk'):
            continue
        digest=hashlib.sha256(h['Site'].encode()).digest()
        i=int.from_bytes(digest[:8],'big')%len(moves)
        batch.append((h,line,moves,i))
        if len(batch)<1000 and len(batch)+games_used<limit:
            continue
        data=''.join(f"{i} {' '.join(m)}\n" for _,_,m,i in batch)
        out=subprocess.check_output([scanner],input=data,text=True).splitlines()
        for (h,line,m,i),result in zip(batch,out,strict=True):
            if result=='error':
                continue
            games_used+=1
            mode=game_mode(h)
            ratings=[int(h[s+'Elo']) for s in ('White','Black')]
            keys=[f'{mode}:{r//200*200}' for r in ratings]
            for j,move in enumerate(m[:10]):
                book[keys[j%2]+'|'+' '.join(m[:j])][move]+=1
            task,ones=result.split('|')
            if task!='-' and games_used<=30000:
                fen,uci=task.rsplit(' ',1)
                player=h[['White','Black'][i%2]].lower()
                fold=hashlib.sha256(player.encode()).digest()[0]%5
                print(json.dumps([fen,uci,i,ratings[i%2],mode,fold]),file=tasks)
            if not ones and '[%eval #' not in line:
                continue
            clocks=re.findall(r'\[%clk (\d+):(\d+):(\d+)\]',line)
            def record(d,j,hit):
                key=keys[j%2]
                add(groups['mate'+str(d)],key,hit)
                if j>=2 and len(clocks)==len(m):
                    a,b,c=map(int,clocks[j-2])
                    bucket='low' if a*3600+b*60+c<=10 else 'high'
                    add(groups['mate'+str(d)],key+':'+bucket,hit)
            for pair in ones.split():
                j,hit=map(int,pair.split(':'))
                record(1,j,hit)
            if '[%eval #' in line:
                ev=re.findall(r'\[%eval ([^\]]+)\]',line)
                if len(ev) not in (len(m),len(m)-1):
                    continue
                for j in range(1,len(m)):
                    if not ev[j-1].startswith('#'):
                        continue
                    sign=(-1)**j
                    d=sign*int(ev[j-1][1:])
                    if 2<=d<=4 and (j<len(ev) or m[j].endswith('#')):
                        hit=m[j].endswith('#') or (ev[j].startswith('#') and 0<sign*int(ev[j][1:])<=d)
                        record(d,j,hit)
        batch.clear()
        tasks.flush()
        if games_used%10000==0:
            print(games_used,flush=True)
        if games_used>=limit:
            break
    assert games_used==limit,games_used
    groups['games']=games_used
    groups['book']={k:[sum(v.values()),v.most_common(4)] for k,v in book.items() if sum(v.values())>=30}
    json.dump(groups,open('scan.local','w'))
if __name__=='__main__':
    extract(sys.argv[1],500000,sys.argv[2])
