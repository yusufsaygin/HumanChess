import json,subprocess,sys,itertools

def process(rows,scanner):
    payload=''.join('-1 -1 '+' '.join(m)+'\n' for m,*_ in rows)
    results=subprocess.check_output([scanner],input=payload,text=True).splitlines()
    for (_,mode,r,folds,low),line in zip(rows,results,strict=True):
        if line=='error':continue
        for item in line.rstrip(';').split(';') if line else []:
            p,fen,played,_,n,c=item.split('|')
            j=int(p)
            print(0,r[j%2],mode,folds[j%2],low[j-2],n,c,fen,played,'-',sep='|')

if __name__=='__main__':
    data=map(json.loads,sys.stdin)
    while rows:=list(itertools.islice(data,500)):
        process(rows,sys.argv[1])
