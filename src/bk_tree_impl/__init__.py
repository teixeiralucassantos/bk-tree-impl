"""BK-tree for approximate string search by edit distance, built from scratch."""

from .bk_tree import BKTree, levenshtein_distance

__version__ = "0.1.0"

__all__ = ["BKTree", "levenshtein_distance"]
