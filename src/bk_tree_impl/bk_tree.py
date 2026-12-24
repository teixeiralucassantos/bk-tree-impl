"""A BK-tree (Burkhard-Keller tree) - built from scratch - for
approximate string search: "every word within edit distance k of
this query" without comparing the query against every word in the
set.

## The triangle inequality is what makes this work

Levenshtein edit distance is a metric, so it obeys the triangle
inequality: `|distance(query, a) - distance(a, b)| <= distance(query, b)`
for any three strings. A BK-tree exploits this at search time:
having just computed `distance(query, node)` while visiting `node`,
*every* child reached by an edge labeled `d` is known to be at
distance exactly `d` from `node` - so if `distance(query, node)` is
far from `d` (specifically, outside `[distance(query, node) - k,
distance(query, node) + k]`), that whole child subtree can be
skipped without visiting it, since nothing in it could possibly be
within `k` of the query.

## Construction

Each node's children are keyed by their exact edit distance *from
that node* (not from the root) - inserting a new word walks down
from the root, at each node computing the edit distance to the new
word and following the child edge labeled with that exact
distance, creating a new child edge if none exists yet. This is
what gives every node's child count a natural bound: two different
words can share a parent only if they are the same distance from
it, which for real-world word sets keeps branching factors
modest.
"""

from __future__ import annotations

__all__ = ["BKTree"]


def levenshtein_distance(a: str, b: str) -> int:
    """The minimum number of single-character insertions,
    deletions, or substitutions to turn `a` into `b`."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    previous_row = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current_row = [i] + [0] * len(b)
        for j, char_b in enumerate(b, start=1):
            cost = 0 if char_a == char_b else 1
            current_row[j] = min(
                previous_row[j] + 1,
                current_row[j - 1] + 1,
                previous_row[j - 1] + cost,
            )
        previous_row = current_row

    return previous_row[-1]


class _Node:
    __slots__ = ("word", "children")

    def __init__(self, word: str) -> None:
        self.word = word
        self.children: dict[int, "_Node"] = {}


class BKTree:
    """A BK-tree over a growable set of words, supporting
    insertion and approximate (edit-distance-bounded) search."""

    def __init__(self) -> None:
        self._root: "_Node | None" = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def insert(self, word: str) -> None:
        """Adds `word` to the tree. Inserting a word already
        present is a no-op (it is not duplicated)."""
        if self._root is None:
            self._root = _Node(word)
            self._size = 1
            return

        current = self._root
        while True:
            distance = levenshtein_distance(word, current.word)
            if distance == 0:
                return

            child = current.children.get(distance)
            if child is None:
                current.children[distance] = _Node(word)
                self._size += 1
                return
            current = child

    def search(self, query: str, max_distance: int) -> list[tuple[str, int]]:
        """Returns every word within `max_distance` of `query`,
        as `(word, distance)` pairs, pruning subtrees the triangle
        inequality rules out entirely."""
        if max_distance < 0:
            raise ValueError("max_distance must be non-negative")

        results: list[tuple[str, int]] = []
        if self._root is not None:
            self._search(self._root, query, max_distance, results)
        return results

    def _search(self, node: _Node, query: str, max_distance: int, results: list[tuple[str, int]]) -> None:
        distance = levenshtein_distance(query, node.word)
        if distance <= max_distance:
            results.append((node.word, distance))

        for edge_distance, child in node.children.items():
            if distance - max_distance <= edge_distance <= distance + max_distance:
                self._search(child, query, max_distance, results)
