"""Count only decisions played by titled GMs, not their opponents."""
import json,sys
from collections import defaultdict
from pathlib import Path

def aggregate(lines):
    counts=defaultdict(lambda:[0,0,set()])
    for line in lines:
        d,r,mode,player,low,n,c,fen,played,seq=line.strip().split('|')
        hit=played in seq.split(',') if d=='1' else played=='1'
        for suffix in ('',':low' if low=='1' else ':high'):
            row=counts[f'{mode}:{d}{suffix}']
            row[0]+=int(hit)
            row[1]+=1
            row[2].add(player)
    return {key:[hits,n,len(players)] for key,(hits,n,players) in sorted(counts.items())}

if __name__=='__main__':
    Path('gm_rates.json').write_text(json.dumps(aggregate(sys.stdin),indent=1)+'\n')
