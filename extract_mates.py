import hashlib, re, subprocess, sys
from sample import games, game_mode

def batch_rows(batch,scanner):
    data=''.join(' '.join(map(str,[*targets,-1,*moves]))+'\n' for h,line,moves,targets in batch)
    results=subprocess.check_output([scanner],input=data,text=True).splitlines()
    for (h,line,moves,targets),result in zip(batch,results,strict=True):
        if not result or result=='error':
            continue
        clocks=re.findall(r'\[%clk (\d+):(\d+):(\d+)\]',line)
        for decision in result.rstrip(';').split(';'):
            p,fen,played,mates,n,c=decision.split('|')
            j=int(p)
            side=['White','Black'][j%2]
            fold=hashlib.sha256(h[side].lower().encode()).digest()[0]%5
            a,b,s=map(int,clocks[j-2])
            print(1 if mates else targets[j],h[side+'Elo'],game_mode(h),fold,int(a*3600+b*60+s<=10),n,c,fen,played,mates or '-',sep='|')

def extract(path,scanner):
    batch=[]
    count=0
    for h,line in games(path):
        moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if not moves or len(moves)!=line.count('[%clk'):
            continue
        targets={}
        if '[%eval #' in line:
            ev=re.findall(r'\[%eval ([^\]]+)\]',line)
            if len(ev) in (len(moves),len(moves)-1):
                for j,x in enumerate(ev[:len(moves)-1],1):
                    if x.startswith('#') and 2<=(d:=(-1)**j*int(x[1:]))<=4:
                        targets[j]=d
        batch.append((h,line,moves,targets))
        count+=1
        if len(batch)==2000:
            batch_rows(batch,scanner)
            batch.clear()
            if count%50000==0:
                print(count,file=sys.stderr)
            if count==500000:
                return
    raise ValueError('Incomplete archive prefix')
if __name__=='__main__':
    extract(*sys.argv[1:])
