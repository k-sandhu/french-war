# The one-in-909-million French War deal

Shuffle four copies each of five ranks and deal ten cards to each player. How often will both players play all ten cards and collect exactly ten back, **nine passes in a row**?

**336 of the 305,540,235,000 ordered rank deals do it. No deal completes a tenth consecutive balanced pass.** With one independent, uniformly random shuffle every second, the expected wait for any of the 336 is about 29 years.

[See all 336 deals](nine-pass-deals.csv) · [Run the verifier](count_nine_pass_deals.py) · [Inspect the exhaustive search](crossing_exhaust.rs)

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
