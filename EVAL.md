# Prajna benchmark

_Last run: 2026-12-21 01:06 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **79%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.3s / 21.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 16.0s |
| rag | all | ✅ | ✅ | 75% | 67% | 8 | 16.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 4.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.4s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 67% | 8 | 4.2s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 1.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 44% | 57% | 8 | 5.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.3s |
| llm-hallucination | academic | ✅ | ✅ | 90% | 100% | 8 | 17.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 15.1s |
| vector-db | all | ✅ | ✅ | 82% | 93% | 8 | 23.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 83% | 8 | 17.4s |
| hn-rust | tech | ✅ | ✅ | 20% | 100% | 1 | 20.0s |
| hn-local-llm | tech | ✅ | ✅ | 87% | 100% | 8 | 21.2s |
| tcp-udp | wiki | ✅ | ✅ | 67% | 50% | 8 | 2.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 1.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.0s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
