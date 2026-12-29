"""Cross-check the fast scanner against independent python-chess move generation."""
import io, itertools, subprocess, sys, chess.pgn
from sample import games
from build_stats import mating_moves

def verify(path, scanner):
    lines, expected = [], []
    for h, line in itertools.islice(games(path),100):
        g=chess.pgn.read_game(io.StringIO(line))
        assert not g.errors
        b=g.board()
        moves, found=[],[]
        for i,m in enumerate(g.mainline_moves()):
            moves.append(b.san(m))
            if b.legal_moves.count()>1 and (mates:=mating_moves(b)):
                found.append(f'{i}:{int(m in mates)}')
            b.push(m)
        lines.append('0 '+' '.join(moves))
        expected.append(found)
    results=subprocess.check_output([scanner],input='\n'.join(lines)+'\n',text=True)
    assert len(expected)==100 and [r.split('|')[1].split() for r in results.splitlines()]==expected
    print(len(expected),sum(map(len,expected)), 'OK')

if __name__=='__main__':
    verify(*sys.argv[1:])
