# Prajna benchmark

_Last run: 2026-12-11 01:12 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **10.1s / 25.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 17.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 21.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 6.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.3s |
| photosynthesis | wiki | ✅ | ✅ | 67% | 83% | 6 | 7.6s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 20.8s |
| taj-mahal | wiki | ✅ | ✅ | 83% | 100% | 8 | 14.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 20% | 8 | 9.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 10.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 17.9s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 12.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 9.7s |
| hn-local-llm | tech | ✅ | ✅ | 89% | 100% | 8 | 13.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 25.6s |
| inflation | wiki | ✅ | ✅ | 95% | 95% | 7 | 27.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 21.7s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 8.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 7.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 10.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
