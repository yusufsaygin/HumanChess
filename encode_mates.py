"""Turn verified opportunities into anonymous, pre-move training features."""
import json,sys
from fit_mates import parse

for path in sys.argv[1:]:
    with open(path) as stream:
        for line in stream:
            print(json.dumps(parse(line),separators=(',',':')))
