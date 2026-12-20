# Prajna benchmark

_Last run: 2026-12-20 01:10 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.9s / 77.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| transformer-paper | all | ✅ | ✅ | 80% | 100% | 8 | 75.7s |
| rag | all | ✅ | ✅ | 94% | 93% | 8 | 17.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 5.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| photosynthesis | wiki | ✅ | ✅ | 75% | 78% | 8 | 4.9s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 50% | 50% | 8 | 5.0s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.7s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 14.3s |
| small-lms | academic | ✅ | ✅ | 100% | 93% | 8 | 17.7s |
| vector-db | all | ✅ | ✅ | 81% | 85% | 8 | 84.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.2s |
| hn-rust | tech | ✅ | ✅ | 82% | 89% | 4 | 6.6s |
| hn-local-llm | tech | ✅ | ✅ | 94% | 100% | 8 | 77.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 6.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.3s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
