"""Count five- to nine-pass deals under natural-order French War.

Python 3 and rustc suffice. The Rust enumerator visits all paired output states.
For the nine-pass result, this script constructs and replays every predecessor.
Run from any working directory with the companion crossing_exhaust.rs present.
"""
import argparse
import csv
import math
import subprocess
import tempfile
from collections import Counter
from itertools import combinations
from pathlib import Path

def packets(hand):
    """Recover each capture as a sequence of tied ranks and the deciding pair."""
    result = []
    for a, b in zip(hand[::2], hand[1::2]):
        assert a >= b
        if a > b:
            result.append(((a, b), []))
        elif result:
            result[-1][1].append(a)
        else:
            return []
    return result

def predecessors(state):
    a, b = map(packets, state)
    if not a or not b:
        return
    for wins_a in combinations(range(len(a) + len(b)), len(a)):
        streams = [iter(a), iter(b)]
        hands = [[], []]
        for i in range(len(a) + len(b)):
            winner = int(i not in wins_a)
            (high, low), ties = next(streams[winner])
            for hand in hands:
                hand.extend(reversed(ties))
            hands[winner].append(high)
            hands[1-winner].append(low)
        yield tuple(tuple(hand) for hand in hands)

def forward(state):
    """Resolve the next ten paired draws, independently of the inverse decoder."""
    new = [[], []]
    pot = []
    for a, b in zip(*state):
        pot.extend((min(a, b), max(a, b)))
        if a != b:
            new[int(a < b)].extend(reversed(pot))
            pot.clear()
    if not pot and all(len(hand) == 10 for hand in new):
        return tuple(tuple(hand) for hand in new)
    return None

def run(write_deals=None):
    src = Path(__file__).with_name("crossing_exhaust.rs")
    deepest = []
    exact = Counter()
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        binary = root / "enumerate.exe"
        subprocess.run(["rustc", "-O", "--edition", "2021", str(src), "-o", str(binary)], check=True)
        log = subprocess.check_output([str(binary), "5", "4", str(root / "states")], text=True)
        print(log.strip())
        assert "tested=664399530 ultimately_periodic=0" in log
        for file in root.glob("states_*.txt"):
            for line in file.read_text().splitlines():
                a, b, depth = line.split()
                depth = int(depth)
                state = tuple(tuple(map(int, s)) for s in (a,b))
                won = [len(packets(hand)) for hand in state]
                if min(won):
                    weight = math.comb(sum(won), won[0])
                    orientations = 1 if a == b else 2
                    exact[depth+1] += orientations * weight
                if depth >= 8:
                    deepest.append((depth, state))
    assert len(deepest) == 3 and all(n == 8 for n, _ in deepest)
    deals = set()
    for _, pair in sorted(deepest):
        for target in (pair, pair[::-1]):
            starts = set(predecessors(target))
            assert len(starts) == 56 and not (starts & deals)
            deals.update(starts)
            for start in starts:
                assert Counter(start[0] + start[1]) == {rank:4 for rank in range(1,6)}
                assert forward(start) == target
                h = start
                for _ in range(9):
                    h = forward(h)
                    assert h is not None
                assert forward(h) is None
    total = math.factorial(20) // math.factorial(4)**5
    assert total == 305540235000 and len(deals) == exact[9] == 336
    rows = [
        tuple("".join(map(str, hand)) for hand in deal)
        for deal in sorted(deals)
    ]
    header = ("hand_a_top_first", "hand_b_top_first")
    if write_deals is not None:
        with write_deals.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
    else:
        with src.with_name("nine-pass-deals.csv").open(encoding="utf-8", newline="") as saved:
            reader = csv.reader(saved)
            assert tuple(next(reader)) == header
            assert [tuple(row) for row in reader] == rows
    print("Total ordered rank deals", total)
    for k in range(5, 11):
        print("At least", k, "balanced passes", sum(n for d, n in exact.items() if d >= k))
    print("All", len(deals), "maximizing deals replayed individually.")
    return exact

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-deals", type=Path, help="write all 336 verified starts to a CSV")
    run(parser.parse_args().write_deals)
