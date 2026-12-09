# CONTEXT: words this project uses

| term | meaning |
|---|---|
| bank | one synthetic memory: a Mnemosyne SQLite database built from one seed (`banks/seedN/bank.db`) |
| canonical arm | the part of explicit recall that reads canonical slots (`CanonicalStore`) and scores them from token overlap, 0.72 to 1.0 |
| beam arm | the part of explicit recall that reads working and episodic memory through `BeamMemory.recall()`; its score is a fused semantic and lexical value |
| merge | how explicit recall combines the two arms before it cuts the list to `limit` |
| dense score | cosine of the query vector and a text vector, same embedder; the beam reports `dense_score` 0.0 for rows it never embedded, which is a placeholder and not a measurement |
| admission floor | the smallest measured dense score in the beam results; the opt-in path admits a canonical row only at or above it |
| topic | one invented thing the user keeps notes about (a kiln studio, an apiary, a choir) |
| detail | one of the eight facts a topic has; details 0 and 1 live only in the canonical summary, 2 to 4 only as working facts, 5 to 7 only as conversation fragments |
| diffuse summary | a canonical topic summary that lists the label of every detail it tracks, so it overlaps with any question about the topic |
| question class | `canonical`, `persona`, `fact`, `chat` (where the answer lives) or `unanswerable` (stored nowhere) |
| `must` | strings that a result must all contain to count as the answer; the generator proves that exactly one stored text matches |
| arm (benchmark) | one adapter code tree plus one flag setting, run on the same bank (`main`, `main_repeat`, `prefix_on`, `fix_off`, `fix_on`) |
| rank 1, top 3, top 5, MRR | the share of answerable questions answered at rank 1, within rank 3, within rank 5, and the mean of 1 divided by the rank |
| noise floor | what `main_repeat` shows: the difference between two runs of identical code |
