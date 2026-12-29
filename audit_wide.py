"""Compare the new scanner against python-chess on games from across the CSV."""
import chess,sys
from expand_cc import scan,scan_batch
from build_stats import mating_moves

def audit(archive,old,scanner):
    import expand_cc
    expand_cc.scanner=scanner
    games=[]
    for k,rows in enumerate(scan(archive,old)):
        if k%9==0:games.append(rows[0])
    _,results=scan_batch(games)
    total=excluded=0
    for (_,moves,*_),result in zip(games,results,strict=True):
        if result=='error':
            excluded+=1
            continue
        b=chess.Board()
        groups={}
        for j,san in enumerate(moves):
            if b.legal_moves.count()>1 and (ms:=mating_moves(b)):
                groups[j]={m.uci() for m in ms}
                total+=1
            b.push_san(san)
        found={}
        for entry in result.rstrip(';').split(';') if result else []:
            p,fen,played,mates,n,c=entry.split('|')
            if mates:found[int(p)]=set(mates.rstrip(',').split(','))
        assert groups==found
    assert len(games)-excluded>=90
    print('Audited games, opportunities and excluded records:',len(games)-excluded,total,excluded)

if __name__=='__main__':
    audit(*sys.argv[1:])
