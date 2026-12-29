"""Additional positions only for movers rated below 900."""
from sample import games
from extract_mates import batch_rows
import re,sys

def supplement(path,scanner,scope="low"):
    batch=[]
    for h,line in games(path):
        if scope=="high" and "[%eval #" not in line:
            continue
        if scope=="low" and min(int(h[s+"Elo"]) for s in ("White","Black"))>=900:
            continue
        moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if not moves or len(moves)!=line.count('[%clk'):
            continue
        ev=re.findall(r'\[%eval ([^\]]+)\]',line)
        targets={}
        if len(ev) in (len(moves),len(moves)-1):
            for j,x in enumerate(ev[:len(moves)-1],1):
                if x.startswith('#') and 2<=(d:=(-1)**j*int(x[1:]))<=4:
                    targets[j]=d
        batch.append((h,line,moves,targets))
        if len(batch)==1000:
            batch_rows(batch,scanner)
            batch.clear()
    # Preserve the February sample boundary at the last complete batch.
    if batch and not path.endswith("02.zst"):
        batch_rows(batch,scanner)
if __name__=='__main__':
    supplement(*sys.argv[1:])
