"""Balance additional engine work across sparse rating bins with fixed-seed reservoirs."""
import json,random,sys
from collections import defaultdict,Counter

def reservoir(stream,cap=300):
    rng=random.Random(91275)
    seen=Counter()
    groups=defaultdict(list)
    for line in stream:
        row=json.loads(line)
        key=(row[4],row[3]//200)
        seen[key]+=1
        bucket=groups[key]
        if len(bucket)<cap:
            bucket.append(line)
        else:
            index=rng.randrange(seen[key])
            if index<cap:bucket[index]=line
    for key in sorted(groups):
        yield from groups[key]

if __name__=='__main__':
    sys.stdout.writelines(reservoir(sys.stdin))
