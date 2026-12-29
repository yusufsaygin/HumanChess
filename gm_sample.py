"""Keep only the GM side's decisions from Lichess rated standard games."""
import sys,re,subprocess,hashlib
from build_stats import open_pgn,eligible,game_mode

def extract(path,scanner):
    games=[]
    seen=set()
    with open_pgn(path) as f:
        headers=[]
        for line in f:
            if line.startswith('['):
                headers.append(line)
            elif line.startswith('1. '):
                raw=''.join(headers)
                headers=[]
                if 'Title "GM"]' not in raw or not line.endswith('\n'):
                    continue
                h=dict(re.findall(r'^\[(\w+) "([^"]*)"\]',raw,re.M))
                if not eligible(h) or h['Site'] in seen or h['White']==h['Black']:
                    continue
                seen.add(h['Site'])
                moves=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
                clocks=re.findall(r'\[%clk (\d+):(\d+):(\d+)\]',line)
                if not moves or len(moves)!=len(clocks):
                    continue
                ev=re.findall(r'\[%eval ([^\]]+)\]',line)
                targets={}
                if len(ev) in (len(moves),len(moves)-1):
                    for j,x in enumerate(ev[:len(moves)-1],1):
                        if x.startswith('#') and 2<=(d:=(-1)**j*int(x[1:]))<=4:
                            targets[j]=d
                games.append((h,moves,clocks,targets))
    print(path,len(games),file=sys.stderr)
    data=''.join(' '.join(map(str,[*t,-1,*m]))+'\n' for h,m,c,t in games)
    results=subprocess.check_output([scanner],input=data,text=True).splitlines()
    for (h,moves,clocks,targets),result in zip(games,results,strict=True):
        if not result or result=='error':
            continue
        for decision in result.rstrip(';').split(';'):
            p,fen,played,mates,n,c=decision.split('|')
            j=int(p)
            side=['White','Black'][j%2]
            if h.get(side+'Title')!='GM' or j<2:
                continue
            a,b,s=map(int,clocks[j-2])
            player=hashlib.sha256(h[side].lower().encode()).hexdigest()
            print(1 if mates else targets[j],h[side+'Elo'],game_mode(h),player,int(a*3600+b*60+s<=10),n,c,fen,played,mates or '-',sep='|')

if __name__=='__main__':
    extract(*sys.argv[1:])
