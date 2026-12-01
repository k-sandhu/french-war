# The one-in-909-million French War deal

Shuffle four copies each of five ranks and deal ten cards to each player. How often will both players play all ten cards and collect exactly ten back, **nine passes in a row**?

**We found all 336 deals that do it, out of 305,540,235,000 ordered rank deals, and proved by exhaustive computation that nine is the maximum.** With one independent, uniformly random shuffle every second, the expected wait for any of the 336 is about 29 years.

[See all 336 deals](nine-pass-deals.csv) · [Run the verifier](count_nine_pass_deals.py) · [Inspect the exhaustive search](crossing_exhaust.rs)

## What was already known?

Jean-Paul Delahaye and Philippe Mathieu gave the formula for the number of deals in 1995. In February 2025, Clément Courbet published a search of the same five-rank game. His program recorded loops and game lengths. His final log reports zero loops in the run and gives the starting hands for a 453-trick game. [1995 paper, box 2](https://www.cristal.univ-lille.fr/~jdelahay/pls/1995/030.pdf#page=2) · [Courbet's results](https://github.com/legrosbuffle/bataille_cpp/blob/26848b8b6669bc0e34a22134b5e75eb6ab118dcc/results/c4v5.txt#L197-L201) · [Statistics his program recorded](https://github.com/legrosbuffle/bataille_cpp/blob/26848b8b6669bc0e34a22134b5e75eb6ab118dcc/bataille.cc#L202-L218)

Our question was how many consecutive passes can end with both hands back at ten cards. In an English- and French-language literature search on November 30, 2026, we found no earlier published report of the nine-pass maximum or the exact count of 336 starting deals. Related work by Tanya Khovanova and Atharva Pathak counted passes through a player's hand in a single-suit game with distinct ranks. [Khovanova and Pathak, *Combinatorial Aspects of the Card Game War*](https://arxiv.org/abs/2202.00473)

## Same game, two different records

| Starting deal | Consecutive balanced passes from the start | Completed tricks before the game ends |
| --- | ---: | ---: |
| Courbet's published 453-trick deal | 1 | 453 |
| Each of the 336 deals attaining our maximum | 9 | 86 |

In Courbet's deal the first ten paired draws return ten cards to each player. After the next ten, one holds 18 cards and the other holds two. Our 336 deals follow a different path. Up to swapping the players, their 168 distinct starts collapse to three ordered rank positions after one pass, then **a single position after two passes**. From there they all play the same finish.

Courbet's published loop starts with the sorted deck and calls `next_permutation` after each game. Its log ends after the first 152,770,117,500 ordered deals. This prefix omits, for example, every deal where both players start with a 5, even after allowing a player swap. Checking each of our deals' lexicographic indices shows that **all 168 pairs of hands occurred in that prefix** in at least one player order. His published statistics do not record their consecutive balanced passes. Our contribution is the proof that nine is the maximum, the classification of all deals attaining it, and the replay showing where their paths meet. [Courbet's enumeration loop](https://github.com/legrosbuffle/bataille_cpp/blob/26848b8b6669bc0e34a22134b5e75eb6ab118dcc/explore.cc#L24-L45)

Run `python compare_courbet.py` to replay the comparison and check which deals his search visited. It takes Python alone. [Comparison verifier](compare_courbet.py)

## Play one

Read each hand from left to right, top card first. Rank 5 is the highest.

```text
A   1 3 3 5 5 2 3 1 2 2
B   1 1 3 2 4 5 5 4 4 4
```

Each player reveals one card. On a tie both reveal another immediately. The winner places the deciding high card, then the deciding low card, under their hand, followed by the tied pairs from newest to oldest. A pass is balanced when both players have played their ten starting cards, the last trick is settled, and both again hold ten. A game can continue after its first unbalanced pass.

![Counts of starting deals reaching five to ten balanced passes, alongside an example nine-pass deal.](french-war-nine-passes.png)

## Reproduce the count

Run this from the repository with Python 3.8 or later and Rust 1.63 or later. No third-party packages are needed. The checker builds the enumerator in a temporary directory, counts the deals, replays all 336, and compares them with the published CSV.

```sh
python count_nine_pass_deals.py
```

The final line should read `All 336 maximizing deals replayed individually.` To regenerate the CSV, run `python count_nine_pass_deals.py --write-deals nine-pass-deals.csv`.

## Where 336 comes from

After a balanced pass, each hand is a sequence of five pairs. The first card of each pair is at least as high as the second. Every capture starts with a strictly descending pair (the deciding cards), followed by any tied pairs.

The Rust program enumerates every position with that pair structure and the required rank counts. Exchanging the two players gives an equivalent position, leaving **664,399,530** positions to check. Exactly **three** of them support eight further balanced passes. None supports nine.

For each of the three, work backward one pass. The deciding pairs tell us that one player won three tricks and the other won five. The order of each player's captures is fixed by their hand. The two lists of captures can be interleaved in exactly 56 ways (8 choose 3). Every interleaving gives a different starting deal, which the Python verifier reconstructs and plays forward. Accounting for the two ways to name the players gives **3 × 56 × 2 = 336**.

The denominator counts ordered hands for two named players with suits ignored. Concatenating the two hands gives one sequence of twenty ranks, so there are **20! / (4!)⁵ = 305,540,235,000** possible deals. Each has the same probability when the twenty physical cards are uniformly shuffled.

## Connection to the 52-card question

This count arose while trying to extend a published 32-card cycle by inserting twenty cards that play independently. The nine-pass limit applies to that five-rank addition. Finding a standard 52-card deal with recurring ties inside a loop remains a separate question. [Mathieu and Delahaye's game, rules and published examples](https://github.com/cristal-smac/bataille)
