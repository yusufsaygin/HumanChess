"""One deterministic decision per Lichess game, stratified by mover rating."""
import sys, json, re, hashlib, multiprocessing, pathlib
import chess.engine
from sample import games

def decisions(path):
    counts = [0]*5
    for h,line in games(path):
        if h['UTCDate']<'2025.08.01': raise ValueError('Training period')
        moves = re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if not moves or len(moves)!=line.count('[%clk'):
            continue
        i = int(hashlib.sha256(h['Site'].encode()).hexdigest(),16)%len(moves)
        rating = int(h['BlackElo' if i%2 else 'WhiteElo'])
        group = sum(rating>=v for v in (1000,1400,1800,2200))
        if counts[group]>=1000 or rating>2500:
            continue
        b=chess.Board()
        for san in moves[:i]:
            b.push_san(san)
        if b.is_game_over():
            continue
        counts[group]+=1
        yield b.fen(),rating,b.parse_san(moves[i]).uci(),group
        if min(counts)==1000:
            break

def analyse(batch):
    command=['node',str(next(pathlib.Path.cwd().glob('stockfish*single*.js')))]
    with chess.engine.SimpleEngine.popen_uci(command) as engine:
        for fen,rating,played,group in batch:
            b=chess.Board(fen)
            lines=engine.analyse(b,chess.engine.Limit(depth=8),multipv=b.legal_moves.count(),game=object())
            yield_row=[[x['pv'][0].uci(),x['score'].relative.mate(),x['score'].relative.score()] for x in lines]
            print(json.dumps([fen,rating,played,group,yield_row]),flush=True)

if __name__=='__main__':
    rows=list(decisions(sys.argv[1]))
    if len(rows)!=5000: raise ValueError(f"Only {len(rows)} decisions")
    with multiprocessing.Pool(7) as pool:
        pool.map(analyse,[rows[i::7] for i in range(7)])
