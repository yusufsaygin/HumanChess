"""Recount move prefixes on both disjoint inputs without storing a full trie."""
from collections import defaultdict,Counter
import sys,json
from chesscom_data import games

def prefixes(old,new):
    for _,r,m,_ in games(old):
        yield r['time_class'],[int(r[k+'_rating']) for k in ('white','black')],m[:10]
    with open(new) as f:
        for line in f:
            mode,w,b,*m=line.split()
            yield mode,[int(w),int(b)],m

def build(old,new):
    result={}
    counts=Counter()
    # Process later plies in small batches to limit memory on diverse openings.
    for lo,hi in [(0,6),(6,8),(8,10)]:
        book=defaultdict(Counter)
        for mode,ratings,moves in prefixes(old,new):
            if not lo:counts[mode]+=1
            for j in range(lo,min(hi,len(moves))):
                key=f'{mode}:{ratings[j%2]//200*200}|'+ ' '.join(moves[:j])
                book[key][moves[j]]+=1
        result.update({k:[sum(v.values()),v.most_common(4)] for k,v in book.items() if sum(v.values())>=30})
        print(counts,len(result),flush=True)
    return result

if __name__=='__main__':
    with open('openings.local','w') as f:
        json.dump(build(*sys.argv[1:]),f)
