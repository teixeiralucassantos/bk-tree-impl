import random
import string

import pytest

from bk_tree_impl import BKTree, levenshtein_distance


def _brute_force_levenshtein(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    return dp[m][n]


def _brute_force_search(words, query, max_distance):
    return sorted(
        (word, levenshtein_distance(query, word))
        for word in words
        if levenshtein_distance(query, word) <= max_distance
    )


class TestLevenshteinDistance:
    def test_identical_strings_have_distance_zero(self):
        assert levenshtein_distance("cat", "cat") == 0

    def test_distance_from_or_to_the_empty_string_is_the_other_length(self):
        assert levenshtein_distance("", "cat") == 3
        assert levenshtein_distance("cat", "") == 3

    def test_a_single_substitution_has_distance_one(self):
        assert levenshtein_distance("cat", "bat") == 1

    def test_matches_brute_force_dynamic_programming(self):
        assert levenshtein_distance("kitten", "sitting") == _brute_force_levenshtein("kitten", "sitting")


class TestBKTree:
    def test_an_empty_tree_has_no_matches(self):
        tree = BKTree()
        assert tree.search("anything", 5) == []
        assert len(tree) == 0

    def test_inserting_the_same_word_twice_does_not_duplicate_it(self):
        tree = BKTree()
        tree.insert("cat")
        tree.insert("cat")
        assert len(tree) == 1

    def test_search_at_distance_zero_finds_only_exact_matches(self):
        tree = BKTree()
        for word in ["cat", "cats", "bat"]:
            tree.insert(word)
        assert tree.search("cat", 0) == [("cat", 0)]

    def test_search_matches_a_brute_force_scan(self):
        words = ["cat", "cats", "cast", "cost", "dog", "dot", "dots", "bat", "bad", "bath", "batch"]
        tree = BKTree()
        for word in words:
            tree.insert(word)

        for query in ["cat", "cot", "xyz", "batt"]:
            for max_distance in range(4):
                assert sorted(tree.search(query, max_distance)) == _brute_force_search(words, query, max_distance)

    def test_rejects_a_negative_max_distance(self):
        tree = BKTree()
        tree.insert("cat")
        with pytest.raises(ValueError):
            tree.search("cat", -1)

    def test_len_tracks_distinct_insertions(self):
        tree = BKTree()
        for word in ["a", "b", "c"]:
            tree.insert(word)
        assert len(tree) == 3


class TestRandomStressAgainstBruteForce:
    def test_many_random_word_sets_and_queries_match_brute_force_search(self):
        """The core correctness property: BKTree.search must
        return exactly the words a brute-force scan would, across
        many random word sets and queries - this is exactly what
        would catch the triangle-inequality pruning bound skipping
        a subtree it should have visited."""
        rng = random.Random(1)
        alphabet = string.ascii_lowercase[:5]
        for _ in range(20):
            word_count = rng.randint(1, 30)
            words = list({"".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8))) for _ in range(word_count)})

            tree = BKTree()
            for word in words:
                tree.insert(word)
            assert len(tree) == len(words)

            for _ in range(10):
                query = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8)))
                max_distance = rng.randint(0, 5)
                assert sorted(tree.search(query, max_distance)) == _brute_force_search(words, query, max_distance)
