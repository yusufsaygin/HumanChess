"""Supplement sparse upper bands without selecting on the played move."""
from extract_mates import batch_rows
from sample import games,game_mode
import sys,re

def expand(path,scanner):
    batch=[]
    for h,line in games(path):
        rating=max(int(h['WhiteElo']),int(h['BlackElo']))
        mode=game_mode(h)
        if mode=='blitz' or rating<(1700 if mode=='classical' else 2300):
            continue
        if mode=='bullet' and '[%eval #' not in line:
            continue
        moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if not moves or len(moves)!=line.count('[%clk'):
            continue
        targets={}
        ev=re.findall(r'\[%eval ([^\]]+)\]',line)
        if len(ev) in (len(moves),len(moves)-1):
            for j,x in enumerate(ev[:len(moves)-1],1):
                if x.startswith('#') and 2<=(d:=(-1)**j*int(x[1:]))<=4:
                    targets[j]=d
        batch.append((h,line,moves,targets))
        if len(batch)==500:
            batch_rows(batch,scanner)
            batch.clear()
    if batch:
        batch_rows(batch,scanner)

if __name__=='__main__':
    expand(*sys.argv[1:])
