# Prajna benchmark

_Last run: 2026-12-24 01:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **76%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **8.7s / 20.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 11.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 15.3s |
| rag | all | ✅ | ✅ | 100% | 60% | 8 | 16.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 9.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| photosynthesis | wiki | ✅ | ✅ | 83% | 100% | 8 | 15.5s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 80% | 8 | 6.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 50% | 25% | 8 | 8.5s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 5.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 20.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 18.2s |
| vector-db | all | ✅ | ✅ | 88% | 79% | 8 | 26.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 17.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 57% | 8 | 18.7s |
| hn-local-llm | tech | ✅ | ✅ | 80% | 75% | 8 | 20.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 3.9s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.0s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
