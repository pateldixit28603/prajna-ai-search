# Prajna benchmark

_Last run: 2026-12-10 01:38 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.1s / 18.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.7s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 86% | 6 | 5.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 33% | 8 | 18.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| llm-hallucination | academic | ✅ | ✅ | 79% | 100% | 8 | 11.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 75% | 6 | 3.9s |
| hn-local-llm | tech | ✅ | ✅ | 83% | 100% | 8 | 9.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 6.9s |
| inflation | wiki | ✅ | ✅ | 100% | 78% | 7 | 6.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 15.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 33% | 8 | 14.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 15.0s |
| ar-moon | wiki | ✅ | ✅ | 50% | 100% | 8 | 23.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
