"""Compare the published Courbet deal with all 336 nine-pass deals (Python 3.8+)."""
import csv
from collections import Counter, deque
from math import factorial
from pathlib import Path

# Both hands and the run length are from Clément Courbet's C=4,V=5 log.
# https://github.com/legrosbuffle/bataille_cpp/blob/26848b8b6669bc0e34a22134b5e75eb6ab118dcc/results/c4v5.txt
COURBET = ((1, 1, 1, 2, 1, 5, 3, 4, 4, 5), (2, 3, 5, 3, 4, 5, 2, 3, 4, 2))
LOGGED_STARTS = 152_770_117_500
TOTAL = factorial(20) // factorial(4)**5


def replay(hands):
    """Play to the end and retain the uninterrupted sequence of balanced opening passes."""
    assert Counter(hands[0] + hands[1]) == {rank: 4 for rank in range(1, 6)}
    assert tuple(map(len, hands)) == (10, 10)
    queues = list(map(deque, hands))
    draws = tricks = 0
    pot = []
    balanced = []
    first_failure = None
    seen = set()
    while all(queues):
        if not pot:
            state = tuple(tuple(q) for q in queues)
            if state in seen:
                raise AssertionError("Unexpected cycle in a comparison deal")
            seen.add(state)
        a, b = (q.popleft() for q in queues)
        draws += 1
        pot.extend((min(a, b), max(a, b)))
        if a != b:
            queues[int(b > a)].extend(reversed(pot))
            pot.clear()
            tricks += 1
        if first_failure is None and draws % 10 == 0:
            sizes = tuple(map(len, queues))
            if sizes == (10, 10) and not pot:
                balanced.append(tuple(tuple(q) for q in queues))
            else:
                first_failure = sizes, len(pot)
    return tricks, draws, balanced, first_failure


def permutation_index(cards):
    """Zero-based lexicographic index for a permutation of four copies of five ranks."""
    remaining = [0] + [4] * 5
    ways = TOTAL
    index = 0
    for left, rank in zip(range(20, 0, -1), cards):
        index += ways * sum(remaining[:rank]) // left
        ways = ways * remaining[rank] // left
        remaining[rank] -= 1
    assert ways == 1
    return index


def main():
    tricks, draws, passes, first_failure = replay(COURBET)
    assert (tricks, draws, len(passes), first_failure) == (453, 562, 1, ((18, 2), 0))
    with Path(__file__).with_name("nine-pass-deals.csv").open(encoding="utf-8", newline="") as f:
        deals = {tuple(tuple(map(int, hand)) for hand in row) for row in list(csv.reader(f))[1:]}
    assert len(deals) == 336
    equal_positions = [set() for _ in range(10)]
    seen_by_courbet = Counter()
    for hands in deals:
        tricks, draws, passes, _ = replay(hands)
        assert (tricks, draws, len(passes)) == (86, 102, 9)
        for group, state in zip(equal_positions, [hands] + passes):
            group.add(min(state, state[::-1]))
        a, b = hands
        orientations = sum(permutation_index(word) < LOGGED_STARTS for word in (a+b, b+a))
        seen_by_courbet[orientations] += 1
    assert list(map(len, equal_positions)) == [168, 3] + [1] * 8
    assert seen_by_courbet == {1: 252, 2: 84}
    first_start_with_five = (5,) + tuple(sorted([1, 2, 3, 4] * 4 + [5] * 3))
    assert permutation_index(first_start_with_five) == 244_432_188_000 > LOGGED_STARTS
    print("Courbet's published deal: 1 balanced opening pass, 453 tricks, 562 paired draws.")
    print("All 336 nine-pass deals: 9 balanced opening passes, 86 tricks, 102 paired draws.")
    print("Rank positions up to player exchange: 168 at the deal, 3 after one pass, 1 after two.")
    print(f"Of 168 pairs up to player exchange, {seen_by_courbet[1] // 2} appear in his search "
          f"prefix in one orientation and {seen_by_courbet[2] // 2} in both.")


if __name__ == "__main__":
    main()
