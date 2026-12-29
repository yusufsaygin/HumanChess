"""Check the fast scanner against python-chess for a reproducible sample."""
import sys, subprocess, itertools, chess
from chesscom_data import games
from build_stats import mating_moves

def check(path,scanner):
    sample=list(itertools.islice(games(path),100))
    text=''.join('-1 '+' '.join(m)+'\n' for _,_,m,t in sample)
    raw=subprocess.check_output([scanner],input=text,text=True).splitlines()
    opportunities=0
    for (_,_,moves,_),line in zip(sample,raw,strict=True):
        board=chess.Board()
        expected={}
        for j,san in enumerate(moves):
            if board.legal_moves.count()>1 and (mates:=mating_moves(board)):
                expected[j]={m.uci() for m in mates}
                opportunities+=1
            board.push_san(san)
        actual={}
        for entry in line.split(';'):
            if entry:
                j,fen,played,solutions,n,c=entry.split('|')
                actual[int(j)]=set(solutions.rstrip(',').split(','))
        assert actual==expected
    print(len(sample),opportunities)

if __name__=='__main__':
    check(*sys.argv[1:])
