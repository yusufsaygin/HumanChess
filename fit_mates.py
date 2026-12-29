"""Fit per-distance estimators from verified pre-move opportunities."""
import sys, json, chess, math
import numpy as np
from collections import Counter,defaultdict
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from build_stats import calibration_error

TYPES=['smother','back','contact','queen','rook','bishop','knight','pawn','other']

def motif(board):
    king=board.king(board.turn)
    checkers=board.checkers()
    if len(checkers)!=1:
        return 'other'
    sq=next(iter(checkers))
    piece=board.piece_type_at(sq)
    adj=chess.BB_KING_ATTACKS[king]
    if piece==chess.KNIGHT and not (adj & ~board.occupied_co[board.turn]):
        return 'smother'
    if piece==chess.QUEEN and chess.square_distance(sq,king)==1:
        return 'contact'
    if piece in (chess.ROOK,chess.QUEEN) and sq//8==king//8==(0 if board.turn else 7):
        return 'back'
    return chess.piece_name(piece)

def parse(line):
    d,r,mode,fold,low,n,c,fen,played,seq=line.rstrip().split('|')
    moves=seq.rstrip(',').split(',')
    hit=played in moves if d=='1' else bool(int(played))
    count=len(moves) if d=='1' else 1
    if d=='1':
        moves=[min(moves)]
    b=chess.Board(fen)
    first=chess.Move.from_uci(moves[0])
    capture=b.is_capture(first)
    pieces=len(b.piece_map())
    b.push(first)
    check=b.is_check()
    for u in moves[1:]:
        b.push(chess.Move.from_uci(u))
    return [int(d),int(r),mode,int(fold),int(low),int(n),int(c),pieces,count,int(capture),int(check),motif(b),int(hit)]

def fit(rows, pooled=False):
    support=defaultdict(Counter)
    groups=defaultdict(lambda:[0,0])
    X=[]; y=[]; test=[]
    for d,r,mode,fold,low,n,c,pieces,count,capture,check,kind,hit in rows:
        if pooled:
            mode="all"
        z=(r-1500)/500
        X.append([z,z*z,mode=='bullet',mode=='rapid',mode=='classical',low,z*low,
                  math.log(n),c/5,pieces/16,math.log(count),capture,check,
                  *[t==kind for t in TYPES]])
        y.append(hit)
        test.append(fold==0)
        if fold:
            support[mode][r//100]+=1
            support['types'][kind]+=1
        for suffix in ('',':low' if low else ':high'):
            row=groups[f'{mode}:{r//200*200}'+suffix]
            row[0]+=hit
            row[1]+=1
    X,y,test=np.array(X),np.array(y),np.array(test)
    truth=y[test]
    def model(x):
        reg=LogisticRegression(max_iter=1000,C=1).fit(x[~test],y[~test])
        pred=reg.predict_proba(x[test])[:,1]
        return [float(reg.intercept_[0]),*reg.coef_[0].tolist()],float(np.mean((pred-truth)**2)),pred
    weights,brier,p=model(X)
    _,baseline,_=model(X[:,:7])
    metrics=dict(train=int(sum(~test)),test=len(truth),brier=brier,baseline=baseline,
                 auc=float(roc_auc_score(truth,p)),ece=calibration_error(truth,p))
    print(rows[0][0],metrics,support['blitz'][5],flush=True)
    ok=brier<baseline and metrics['ece']<=.05 and len(truth)>=1000
    return dict(weights=weights if ok else None,metrics=metrics,support=support,groups=groups)

def build_models(by):
    models={}
    for d in range(1,5):
        models[d]=fit(by[d])
        models[d]['pooled']=fit(by[d],pooled=True)
    return dict(types=TYPES,models=models)

if __name__=='__main__':
    by=defaultdict(list)
    for line in sys.stdin:
        row=parse(line)
        by[row[0]].append(row)
    with open('mate_models.json','w') as f:
        json.dump(build_models(by),f,indent=1)
