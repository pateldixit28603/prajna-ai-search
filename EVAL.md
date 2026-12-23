# Prajna benchmark

_Last run: 2026-12-23 18:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **81%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.6s / 12.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.0s |
| rag | all | ✅ | ✅ | 89% | 100% | 8 | 10.6s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 9.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| photosynthesis | wiki | ✅ | ✅ | 50% | 100% | 8 | 4.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 17% | 0% | 8 | 9.0s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.2s |
| llm-hallucination | academic | ✅ | ✅ | 82% | 100% | 8 | 12.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 9.0s |
| vector-db | all | ✅ | ✅ | 100% | 64% | 8 | 7.9s |
| dense-retrieval | academic | ✅ | ✅ | 73% | 100% | 8 | 8.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 83% | 8 | 8.2s |
| hn-local-llm | tech | ✅ | ✅ | 79% | 82% | 8 | 11.3s |
| tcp-udp | wiki | ✅ | ✅ | 43% | 33% | 8 | 6.5s |
| inflation | wiki | ✅ | ✅ | 91% | 100% | 8 | 5.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 7.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.8s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 12.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
