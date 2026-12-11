# Prajna benchmark

_Last run: 2026-12-11 04:33 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.5s / 13.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.1s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 9.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 9.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.5s |
| photosynthesis | wiki | ✅ | ✅ | 86% | 100% | 6 | 6.7s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 6.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 0% | 8 | 13.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 8.3s |
| vector-db | all | ✅ | ✅ | 73% | 88% | 8 | 7.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 7.7s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 100% | 8 | 9.1s |
| tcp-udp | wiki | ✅ | ✅ | 83% | 60% | 8 | 6.9s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 6.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 7.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 33% | 8 | 8.3s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 11.9s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 32.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
