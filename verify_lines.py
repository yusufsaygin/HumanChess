"""Check annotated M2–4 candidates and alternatives with bundled Stockfish."""
import chess, chess.engine, sys, pathlib, multiprocessing as mp, atexit

def start():
    global engine
    engine=chess.engine.SimpleEngine.popen_uci(['node',str(next(pathlib.Path(__file__).resolve().parent.glob('stockfish*single*.js')))])
    atexit.register(engine.close)

def verify(line):
    d,r,mode,fold,low,n,c,fen,played,mates=line.rstrip().split('|')
    if d=='1':
        return line
    board=chess.Board(fen)
    limit=chess.engine.Limit(depth=9)
    info=engine.analyse(board,limit,game=object())
    pv=info.get('pv',[])
    if d=='0':
        distance=info['score'].relative.mate()
        if distance not in (2,3,4): return ''
        d=str(distance)
    if info['score'].relative.mate()!=int(d) or len(pv)!=2*int(d)-1:
        return ''
    end=board.copy()
    for m in pv:
        end.push(m)
    if not end.is_checkmate():
        return ''
    hit=pv[0].uci()==played
    if not hit:
        alt=engine.analyse(board,limit,game=object(),root_moves=[chess.Move.from_uci(played)])
        score=alt['score'].relative.mate()
        hit=score is not None and 0<score<=int(d)
    return '|'.join([d,r,mode,fold,low,n,c,fen,str(int(hit)),','.join(m.uci() for m in pv)])+'\n'

if __name__=='__main__':
    with mp.Pool(6,initializer=start) as pool:
        for row in pool.imap(verify,sys.stdin,chunksize=64):
            sys.stdout.write(row)
