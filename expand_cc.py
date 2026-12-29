"""Filter and scan the Leandro Couto Chess.com archive. Run outside web root."""
import csv,io,zipfile,re,hashlib,sys,subprocess,json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def pace(tc):
    if not re.fullmatch(r'\d+(?:\+\d+)?',tc):return None
    seconds,_,inc=tc.partition('+')
    t=int(seconds)+40*int(inc or 0)
    if not t:return None
    return 'bullet' if t<180 else 'blitz' if t<600 else 'rapid'

def scan_batch(rows):
    payload=''.join(f'{i} -1 '+ ' '.join(m)+'\n' for i,m,*_ in rows)
    res=subprocess.check_output([scanner],input=payload,text=True).splitlines()
    return rows,res

def scan(archive,old):
    with open(archive,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='eeb39f5cd90305e712c32ee6058a1e9ac23d09e597bb8a800b92f7afd7584213':
            raise ValueError('Unexpected snapshot')
    seen=set()
    with open(old,encoding='utf8') as f:
        for r in csv.DictReader(f):
            match=re.search(r'\[Link ".*/(\d+)"\]',r['pgn'])
            if match:seen.add(match[1])
    counts=Counter()
    with zipfile.ZipFile(archive) as z,io.TextIOWrapper(z.open('chess_data.csv'),encoding='utf8') as f:
        batch=[]
        for r in csv.DictReader(f,delimiter=';'):
            counts['read']+=1
            mode=pace(r['time_control'])
            link=re.fullmatch(r'https?://(?:www\.)?chess.com/game/live/(\d+)',r['URL'])
            if not mode or not link or link[1] in seen:continue
            if not all(r[s+'_elo'].isdigit() and 100<=int(r[s+'_elo'])<=4000 for s in ['white','black']):continue
            text=r['moves']
            moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',text)
            if not moves or len(moves)!=text.count('[%clk'):continue
            seen.add(link[1])
            ratings=[int(r[s+'_elo']) for s in ['white','black']]
            folds=[hashlib.sha256(r[s].lower().encode()).digest()[0]%5 for s in ['white','black']]
            h=int.from_bytes(hashlib.sha256(link[1].encode()).digest()[:8],'big')
            batch.append((h%len(moves),moves,mode,ratings,folds,text,h))
            if len(batch)==1000:
                yield batch
                batch=[]
        if batch:yield batch
    print(counts,flush=True)

def run(archive,old):
    modes=Counter()
    with ThreadPoolExecutor(3) as pool,open('m1.local','w') as one,open('lines.local','w') as lines,open('book.local','w') as book,open('sample.local','w') as tasks:
        pending=[]
        def save(job):
            batch,res=job.result()
            for (i,m,mode,r,folds,text,h),line in zip(batch,res,strict=True):
                if line=='error':continue
                modes[mode]+=1
                print(mode,*r,*m[:10],file=book)
                clocks=None
                if h%13==0:
                    clocks=re.findall(r'\[%clk (\d+):(\d+):([\d.]+)\]',text)
                    if len(clocks)==len(m):
                        low=[int(3600*int(a)+60*int(b)+float(s)<=10) for a,b,s in clocks]
                        print(json.dumps([m,mode,r,folds,low]),file=lines)
                for decision in line.rstrip(';').split(';') if line else []:
                    p,fen,played,mates,n,c=decision.split('|')
                    j=int(p)
                    if not mates:
                        if r[j%2]<600 or r[j%2]>=2000:
                            print(json.dumps([fen,played,j,r[j%2],mode,folds[j%2]]),file=tasks)
                        continue
                    if clocks is None:clocks=re.findall(r'\[%clk (\d+):(\d+):([\d.]+)\]',text)
                    if len(clocks)!=len(m):continue
                    a,b,s=map(float,clocks[j-2])
                    print(1,r[j%2],mode,folds[j%2],int(3600*a+60*b+s<=10),n,c,fen,played,mates,sep='|',file=one)
        for batch in scan(archive,old):
            pending.append(pool.submit(scan_batch,batch))
            if len(pending)>=5:save(pending.pop(0))
        for job in pending:save(job)
    print(modes,flush=True)
    Path('counts.local').write_text(json.dumps(modes))

if __name__=='__main__':
    scanner=sys.argv[3]
    run(*sys.argv[1:3])
