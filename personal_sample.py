"""One repeated opening decision per player, with earlier games as history."""
from sample import games
import chess, json, sys, re
from collections import defaultdict

def sample(path):
    history=defaultdict(list)
    used=set()
    for h,line in games(path):
        if h["UTCDate"]<"2025.08.01": raise ValueError("Training period")
        stamp=h["UTCDate"]+h["UTCTime"]
        sans=re.findall(r'\d+\.+ ([a-zA-Z0-9=+#-]+)',line)
        if len(sans)<10 or len(sans)!=line.count('[%clk'):continue
        b=chess.Board()
        for i,san in enumerate(sans[:6]):
            color='White' if b.turn else 'Black'
            key=(h[color],tuple(sans[:i]))
            fen=b.fen()
            move=b.push_san(san).uci()
            prior=[m for t,m in history[key] if t<stamp][-29:]
            history[key].append((stamp,move))
            if i>=2 and prior and h[color] not in used and int(h[color+'Elo'])<=2500:
                used.add(h[color])
                yield [fen,int(h[color+'Elo']),move,prior,[m.uci() for m in chess.Board(fen).legal_moves]]
                if len(used)==1000:return
if __name__=='__main__':
    for row in sample(sys.argv[1]):print(json.dumps(row))
