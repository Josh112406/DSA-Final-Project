# DSA Final Project Documentation Paper
## Interactive Search Engine with Autocomplete, Autocorrect, and TF-IDF Ranking

**GitHub Repository:** `<Insert Public GitHub Repo URL Here>`

---

## 1. System Overview
This project implements an interactive desktop search engine in Python (standard library only, no external search or spellcheck libraries) over the shared 30-document corpus in `dataset/docs/`. The system supports live prefix autocomplete, typo detection with *"Did you mean?"* suggestions, and ranked document retrieval for both single-word and multi-word queries.

---

## 2. Data Structures and Algorithms

### 2.1 Inverted Index (Hash Map)
- **How it works:** During startup, each document is tokenized into lowercase alphabetic words. An inverted index (`dict[str, dict[str, int]]`) maps every unique word to a posting map of `{filename: term_frequency}`.
- **Why we chose it:** Instead of scanning all 30 documents linearly on every query ($O(D \cdot W)$), the inverted index retrieves only documents containing the query terms in $O(1)$ average lookup time per term.

### 2.2 TF-IDF Relevance Ranking
- **How it works:** For each matching document, each query term contributes $\text{TF} \times \text{IDF}$, where:
  - $\text{TF}(t, d) = 1 + \ln(\text{count}(t, d))$ (log-normalized term frequency)
  - $\text{IDF}(t) = \ln\left(\frac{N + 1}{\text{df}(t) + 1}\right) + 1$ (smooth inverse document frequency)
  - A query-coverage factor $(0.5 + 0.5 \cdot \frac{\text{matched terms}}{\text{unique query terms}})$ boosts documents that match all words in a multi-word query.
- **Why we chose it:** Raw word counts over-reward common words like `the` or `and`. TF-IDF downweights ubiquitous words while highlighting terms that are specific to a document, producing accurate top-ranked results for both single and multi-word queries.

### 2.3 Trie (Prefix Tree) for Autocomplete
- **How it works:** Every unique word in the dataset is inserted character-by-character into a `Trie`, storing its total corpus frequency at the terminal node. When the user types a prefix of length $p$, the engine walks $p$ edges down the trie, collects all words in that subtree via DFS, and returns the top suggestions sorted by descending frequency.
- **Why we chose it:** Prefix lookup time is $O(p + k)$ (where $k$ is the number of matching completions), independent of total dictionary size, making live keystroke suggestions instantaneous.

### 2.4 Levenshtein Edit Distance (Dynamic Programming) for Autocorrect
- **How it works:** If a query word is not in the vocabulary, the engine computes the Levenshtein edit distance (minimum insertions, deletions, or substitutions) against candidate words within length difference $\le 2$ using a space-optimized $O(\min(m, n))$ DP table. It selects the candidate with the smallest edit distance ($\le 2$), breaking ties by higher corpus frequency.
- **Why we chose it:** Dynamic programming avoids the exponential recomputation of naive recursion and runs in $O(m \cdot n)$ time per candidate pair, reliably catching 1-edit and 2-edit typos (including transpositions such as `netwrok` -> `network`).

---

## 3. Complexity Summary

| Feature | Data Structure / Algorithm | Time Complexity | Space Complexity |
| :--- | :--- | :--- | :--- |
| Indexing | Inverted Index (Hash Map) | $O(T)$ total tokens | $O(V + P)$ vocab + postings |
| Search & Ranking | Inverted Index + TF-IDF | $O(Q \cdot P_{\text{avg}} + R \log R)$ | $O(R)$ matching docs |
| Autocomplete | Trie + DFS | $O(p + k \log k)$ | $O(\Sigma \cdot L)$ |
| Autocorrect | Levenshtein DP | $O(V \cdot m \cdot n)$ | $O(n)$ |

---

## 4. Verification & Standard Test Results
All 16 test cases from `dataset/STANDARD_TEST_CASES.md` were verified via `python test_search_engine.py`:

- **Dataset Loaded:** 30 / 30 documents indexed unmodified.
- **Search & Ranking (5/5 passed):**
  - `dijkstra` -> #1 `doc10_dijkstra_shortest_path.txt` (with `doc24`, `doc06` in top results)
  - `binary search` -> #1 `doc08_binary_search_algorithm.txt` (with `doc04`, `doc09` in top results)
  - `cache memory` -> #1 `doc15_cache_memory_hierarchy.txt` (with `doc20`, `doc14` in top results)
  - `inverted index` -> #1 `doc28_search_engines_inverted_index.txt` (with `doc03`, `doc27` in top results)
  - `microcontroller` -> #1 `doc13_microcontrollers_and_arduino.txt` (with `doc17` in top results)
- **Autocomplete (4/4 passed):** `alg`, `bin`, `net`, `mem` all return the expected dataset suggestions.
- **Autocorrect (7/7 passed):** `algoritm` (1), `dijksta` (1), `binaary` (1), `microcontroler` (1), `databse` (1), `compilor` (1), and `netwrok` (2) all resolve to the exact expected words.

---

## 5. Group Roles and Contributions

| Member Name | Role | Contributions |
| :--- | :--- | :--- |
| `<Member 1>` | Indexing & Ranking Lead | Dataset loading, Inverted Index, TF-IDF scoring |
| `<Member 2>` | Autocomplete & Autocorrect Lead | Trie prefix tree and Levenshtein DP spellchecker |
| `<Member 3>` | GUI Developer | Tkinter interface, live dropdown, "Did you mean?" banner, document viewer |
| `<Member 4>` | Documentation & Testing Lead | Standard test suite (`test_search_engine.py`), verification, documentation paper |
| `<Member 5>` | Integration & QA | End-to-end integration, edge-case testing, repository packaging |
