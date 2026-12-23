# Prajna benchmark

_Last run: 2026-12-23 01:04 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.6s / 11.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.1s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| rag | all | ✅ | ✅ | 86% | 67% | 8 | 11.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 3.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| photosynthesis | wiki | ✅ | ✅ | 60% | 100% | 8 | 4.7s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 71% | 60% | 8 | 5.0s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 1.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 11.6s |
| vector-db | all | ✅ | ✅ | 100% | 70% | 8 | 11.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.7s |
| hn-rust | tech | ✅ | ✅ | 75% | 67% | 8 | 6.3s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 62% | 8 | 8.5s |
| tcp-udp | wiki | ✅ | ✅ | 78% | 29% | 8 | 4.5s |
| inflation | wiki | ✅ | ✅ | 89% | 62% | 8 | 5.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.8s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
