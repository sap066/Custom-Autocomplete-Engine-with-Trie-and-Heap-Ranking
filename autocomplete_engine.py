"""Trie-based prefix lookup, max-heap ranking, and hash-map user history."""
from __future__ import annotations

import heapq
import json
from collections import deque
from pathlib import Path
from typing import Dict, List, Optional


class TrieNode:
    __slots__ = ("children", "frequency", "is_word")

    def __init__(self):
        self.children: Dict[str, TrieNode] = {}
        self.frequency = 0
        self.is_word = False


class AutocompleteEngine:
    def __init__(self, history_size: int = 8):
        self.root = TrieNode()
        # Hash map: user_id -> most recent search terms.
        self.user_history: Dict[str, deque] = {}
        self.history_size = history_size
        self.word_count = 0

    def insert(self, word: str, frequency: int = 1) -> None:
        word = word.strip().lower()
        if not word:
            return
        node = self.root
        for char in word:
            node = node.children.setdefault(char, TrieNode())
        if not node.is_word:
            self.word_count += 1
        node.is_word = True
        node.frequency += max(0, int(frequency))

    def _find_prefix_node(self, prefix: str) -> Optional[TrieNode]:
        node = self.root
        for char in prefix:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def _collect_words(self, node: TrieNode, prefix: str, output: List[tuple]) -> None:
        """Depth-first traversal of the prefix subtree."""
        if node.is_word:
            output.append((prefix, node.frequency))
        for char, child in node.children.items():
            self._collect_words(child, prefix + char, output)

    def search_prefix(self, prefix: str) -> List[tuple]:
        prefix = prefix.strip().lower()
        start = self._find_prefix_node(prefix)
        if start is None:
            return []
        words: List[tuple] = []
        self._collect_words(start, prefix, words)
        return words

    def suggest(self, prefix: str, user_id: str = "guest", limit: int = 5) -> List[dict]:
        """Return top-k matching words using a max-heap (negative priorities).

        Personalization is a small bonus for words appearing in this user's recent
        history. Base frequency remains the main ranking signal.
        """
        prefix = prefix.strip().lower()
        if not prefix or limit <= 0:
            return []
        recent = set(self.get_recent_searches(user_id))
        matches = self.search_prefix(prefix)
        heap = []
        for word, frequency in matches:
            personalized_bonus = 3 if word in recent else 0
            score = frequency + personalized_bonus
            # Negative score turns Python's min-heap into a max-heap.
            heapq.heappush(heap, (-score, -frequency, word))
        results = []
        for _ in range(min(limit, len(heap))):
            neg_score, neg_frequency, word = heapq.heappop(heap)
            results.append({
                "word": word,
                "frequency": -neg_frequency,
                "score": -neg_score,
                "personalized": word in recent
            })
        return results

    def record_search(self, user_id: str, word: str) -> None:
        user_id = user_id.strip() or "guest"
        word = word.strip().lower()
        if not word:
            return
        history = self.user_history.setdefault(user_id, deque(maxlen=self.history_size))
        if word in history:
            history.remove(word)
        history.appendleft(word)

    def get_recent_searches(self, user_id: str) -> List[str]:
        return list(self.user_history.get(user_id, []))

    def stats(self) -> dict:
        return {
            "unique_words": self.word_count,
            "users_with_history": len(self.user_history),
            "history_limit_per_user": self.history_size
        }

    @classmethod
    def from_json(cls, path: Path) -> "AutocompleteEngine":
        engine = cls()
        with open(path, "r", encoding="utf-8") as file:
            records = json.load(file)
        for record in records:
            engine.insert(record["word"], record["frequency"])
        return engine
