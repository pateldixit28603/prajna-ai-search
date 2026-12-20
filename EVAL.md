# Prajna benchmark

_Last run: 2026-12-20 16:29 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.4s / 62.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| rag | all | ✅ | ✅ | 89% | 56% | 8 | 7.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 75% | 8 | 7.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 27% | 100% | 8 | 6.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| llm-hallucination | academic | ✅ | ✅ | 88% | 100% | 8 | 7.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.6s |
| vector-db | all | ✅ | ✅ | 85% | 45% | 8 | 26.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 17.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 7.6s |
| hn-local-llm | tech | ✅ | ✅ | 75% | 92% | 8 | 8.2s |
| tcp-udp | wiki | ✅ | ✅ | 42% | 40% | 8 | 15.1s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 62.6s |
| es-moon | wiki | ✅ | ✅ | 50% | 0% | 8 | 63.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 17.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 75% | 8 | 7.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
