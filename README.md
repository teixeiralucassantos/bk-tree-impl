# bk-tree-impl

A BK-tree (Burkhard-Keller tree) - built entirely from scratch -
for approximate string search: every word within a given edit
distance of a query, pruning whole subtrees the triangle
inequality rules out rather than comparing against every word.

## Decisions worth knowing

- **Levenshtein distance is a metric, so it obeys the triangle
  inequality**: `|distance(query, a) - distance(a, b)| <= distance(query, b)`
  for any three strings. Having just computed `distance(query, node)`
  while visiting a node, every child reached by an edge labeled `d`
  is known to be at distance exactly `d` from that node - so if
  `distance(query, node)` falls outside `[d - max_distance, d +
  max_distance]`, that whole child subtree can be skipped without
  visiting it.
- **Children are keyed by their exact edit distance from their
  parent**, not from the root - inserting a word walks down from
  the root, at each node computing the distance to the new word
  and following (or creating) the child edge labeled with that
  exact distance.
- **Edit distance itself is the classic O(len(a) * len(b))
  dynamic-programming recurrence**, with only the previous row of
  the table kept at a time rather than the whole matrix.

## Usage

```python
from bk_tree_impl import BKTree

dictionary = ["hello", "help", "held", "cell", "sell", "tell"]
spellcheck = BKTree()
for word in dictionary:
    spellcheck.insert(word)

spellcheck.search("helo", 2)   # [("hello", 1), ("help", 1), ("held", 1), ...]
```

## Tests

`pytest` (11 tests) plus an end-to-end demo: a spell-checker
suggestion scenario, a duplicate-insertion-is-a-no-op test, edge
cases (distance-0 exact matches, a huge max distance matching
everything), and 20 random word sets and queries matched against
a brute-force scan.

- `test_many_random_word_sets_and_queries_match_brute_force_search`
  is the strongest available correctness check - confirming
  `search` returns exactly what a brute-force scan would, across
  many random word sets and queries, which is exactly what would
  catch the triangle-inequality pruning bound skipping a subtree
  it should have visited.

## Known limitations

- Levenshtein distance is computed fresh for every node visited
  during a search, with no caching across queries - fine for
  moderate dictionary sizes, but not optimized for very large or
  very frequently queried sets.
- Deletion is not supported; a BK-tree's shape depends on
  insertion order in ways that make removing a word without
  rebuilding the affected subtree significantly more involved.
