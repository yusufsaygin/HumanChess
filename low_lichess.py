"""Independent low rating / Classical sample from the Jan 2025 prefix."""
from sample import games,game_mode
import re,hashlib,json,subprocess,sys
from collections import Counter

def select(path,scanner):
    with open(path,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==open(__file__.replace('low_lichess.py','gm_sources.sha256')).read().splitlines()[-1].split()[0]
    counts=Counter()
    batch=[]
    def flush():
        data=''.join(f'{i} '+ ' '.join(m)+'\n' for i,m,*_ in batch)
        out=subprocess.check_output([scanner],input=data,text=True).splitlines()
        for (i,m,key,r,fold),line in zip(batch,out,strict=True):
            task=line.split('|')[0]
            if task in ('error','-') or counts[key]>=200:continue
            fen,uci=task.rsplit(' ',1)
            counts[key]+=1
            print(json.dumps([fen,uci,i,r,key[0],fold]))
        batch.clear()
    for h,text in games(path):
        mode=game_mode(h)
        if mode!='classical' and min(int(h[k+'Elo']) for k in ['White','Black'])>=800:continue
        moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',text)
        if not moves or len(moves)!=text.count('[%clk'):continue
        i=int.from_bytes(hashlib.sha256(h['Site'].encode()).digest()[:8],'big')%len(moves)
        side=('White','Black')[i%2]
        r=int(h[side+'Elo'])
        key=(mode,r//200)
        if (mode!='classical' and r>=800) or counts[key]>=200:continue
        fold=hashlib.sha256(h[side].lower().encode()).digest()[0]%5
        batch.append((i,moves,key,r,fold))
        if len(batch)==200:flush()
    if batch:flush()

if __name__=='__main__':
    select(*sys.argv[1:])
