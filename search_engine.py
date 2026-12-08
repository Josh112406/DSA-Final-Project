from __future__ import annotations

import math
import re
from pathlib import Path


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def levenshtein_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    prev = list(range(len(b) + 1))
    for i, ch_a in enumerate(a, start=1):
        curr = [i] + [0] * len(b)
        for j, ch_b in enumerate(b, start=1):
            cost = 0 if ch_a == ch_b else 1
            curr[j] = min(
                prev[j] + 1,
                curr[j - 1] + 1,
                prev[j - 1] + cost,
            )
        prev = curr
    return prev[-1]


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end: bool = False
        self.frequency: int = 0


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str, frequency: int = 1) -> None:
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.frequency += frequency

    def autocomplete(self, prefix: str, limit: int = 8) -> list[str]:
        prefix = prefix.lower().strip()
        if not prefix:
            return []

        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]

        matches: list[tuple[int, str]] = []
        self._collect(node, prefix, matches)
        matches.sort(key=lambda item: (-item[0], item[1]))
        return [word for _, word in matches[:limit]]

    def _collect(self, node: TrieNode, current: str, out: list[tuple[int, str]]) -> None:
        if node.is_end:
            out.append((node.frequency, current))
        for ch, child in node.children.items():
            self._collect(child, current + ch, out)


class SearchEngine:
    def __init__(self, docs_dir: str | Path) -> None:
        self.docs_dir = Path(docs_dir)
        self.documents: dict[str, dict[str, str]] = {}
        self.inverted_index: dict[str, dict[str, int]] = {}
        self.word_freq: dict[str, int] = {}
        self.trie = Trie()
        self.total_words = 0
        self._load_and_index()

    def _load_and_index(self) -> None:
        for path in sorted(self.docs_dir.glob("*.txt")):
            content = path.read_text(encoding="utf-8").strip()
            lines = [line.strip() for line in content.splitlines() if line.strip()]
            title = lines[0] if lines else path.stem
            tokens = tokenize(content)

            self.documents[path.name] = {
                "title": title,
                "content": content,
            }
            self.total_words += len(tokens)

            for token in tokens:
                self.word_freq[token] = self.word_freq.get(token, 0) + 1
                postings = self.inverted_index.setdefault(token, {})
                postings[path.name] = postings.get(path.name, 0) + 1

        for word, freq in self.word_freq.items():
            self.trie.insert(word, freq)

    def autocomplete(self, prefix: str, limit: int = 8) -> list[str]:
        return self.trie.autocomplete(prefix, limit=limit)

    def autocorrect_word(self, word: str, max_distance: int = 2) -> tuple[str, int]:
        word = word.lower().strip()
        if not word or word in self.word_freq:
            return word, 0

        best_word = word
        best_dist = max_distance + 1
        best_freq = -1

        for candidate, freq in self.word_freq.items():
            if abs(len(candidate) - len(word)) > max_distance:
                continue
            dist = levenshtein_distance(word, candidate)
            if dist <= max_distance:
                if (dist < best_dist) or (dist == best_dist and freq > best_freq) or (
                    dist == best_dist and freq == best_freq and candidate < best_word
                ):
                    best_word = candidate
                    best_dist = dist
                    best_freq = freq

        return (best_word, best_dist) if best_dist <= max_distance else (word, 0)

    def autocorrect_query(self, query: str) -> tuple[str, list[tuple[str, str, int]]]:
        tokens = tokenize(query)
        corrected_tokens: list[str] = []
        changes: list[tuple[str, str, int]] = []

        for token in tokens:
            fixed, dist = self.autocorrect_word(token)
            corrected_tokens.append(fixed)
            if fixed != token:
                changes.append((token, fixed, dist))

        return " ".join(corrected_tokens), changes

    def search(self, query: str, limit: int = 10) -> list[dict[str, object]]:
        tokens = tokenize(query)
        if not tokens:
            return []

        unique_terms = list(dict.fromkeys(tokens))
        num_docs = len(self.documents)
        scores: dict[str, float] = {}
        matched_counts: dict[str, int] = {}

        for term in unique_terms:
            postings = self.inverted_index.get(term)
            if not postings:
                continue
            idf = math.log((num_docs + 1) / (len(postings) + 1)) + 1.0
            for doc_name, tf_raw in postings.items():
                tf = 1.0 + math.log(tf_raw)
                scores[doc_name] = scores.get(doc_name, 0.0) + (tf * idf)
                matched_counts[doc_name] = matched_counts.get(doc_name, 0) + 1

        ranked = []
        for doc_name, base_score in scores.items():
            coverage = matched_counts[doc_name] / len(unique_terms)
            final_score = base_score * (0.5 + 0.5 * coverage)
            doc = self.documents[doc_name]
            ranked.append(
                {
                    "filename": doc_name,
                    "title": doc["title"],
                    "score": round(final_score, 4),
                    "snippet": self._make_snippet(doc["content"], unique_terms),
                    "content": doc["content"],
                }
            )

        ranked.sort(key=lambda item: (-float(item["score"]), str(item["filename"])))
        return ranked[:limit]

    @staticmethod
    def _make_snippet(content: str, terms: list[str], max_len: int = 180) -> str:
        paragraphs = [p.strip() for p in content.splitlines() if p.strip()]
        body = " ".join(paragraphs[1:]) if len(paragraphs) > 1 else content
        lower_body = body.lower()

        pos = -1
        for term in terms:
            idx = lower_body.find(term)
            if idx != -1:
                pos = idx
                break

        if pos == -1 or len(body) <= max_len:
            return body[:max_len] + ("..." if len(body) > max_len else "")

        start = max(0, pos - 40)
        end = min(len(body), start + max_len)
        prefix = "..." if start > 0 else ""
        suffix = "..." if end < len(body) else ""
        return f"{prefix}{body[start:end].strip()}{suffix}"
