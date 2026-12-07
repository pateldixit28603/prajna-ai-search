# Prajna benchmark

_Last run: 2026-12-07 20:39 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.0s / 6.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 8.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.9s |
| photosynthesis | wiki | ❌ | ✅ | 91% | 90% | 6 | 3.5s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 2.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 25% | 8 | 3.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| llm-hallucination | academic | ✅ | ✅ | 83% | 100% | 8 | 5.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| hn-local-llm | tech | ✅ | ✅ | 75% | 100% | 8 | 6.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.8s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 2.4s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 2.6s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.0s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
