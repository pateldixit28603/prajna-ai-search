# Prajna benchmark

_Last run: 2026-12-06 00:53 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **83%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **89%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **2.9s / 7.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 1.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 4 | 2.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.0s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 6 | 3.1s |
| gita-chapters | wiki | ✅ | ✅ | 67% | 50% | 6 | 2.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.0s |
| hinglish-cuda | wiki | ✅ | ✅ | 42% | 60% | 8 | 3.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.7s |
| llm-hallucination | academic | ✅ | ✅ | 75% | 100% | 8 | 4.4s |
| small-lms | academic | ✅ | ✅ | 92% | 100% | 8 | 5.0s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 2.8s |
| hn-local-llm | tech | ✅ | ✅ | 90% | 100% | 8 | 6.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.6s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| es-moon | wiki | ✅ | ✅ | 33% | 100% | 8 | 2.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.7s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 1.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
