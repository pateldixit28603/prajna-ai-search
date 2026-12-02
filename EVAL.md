# Prajna benchmark

_Last run: 2026-12-02 09:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **85%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.4s / 11.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 7.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 9.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.3s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 86% | 6 | 4.8s |
| gita-chapters | wiki | ✅ | ✅ | 67% | 100% | 6 | 4.6s |
| taj-mahal | wiki | ✅ | ✅ | 83% | 100% | 8 | 6.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 50% | 8 | 17.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| llm-hallucination | academic | ✅ | ✅ | 88% | 86% | 8 | 7.3s |
| small-lms | academic | ✅ | ✅ | 93% | 100% | 8 | 11.0s |
| vector-db | all | ✅ | ✅ | 94% | 93% | 8 | 10.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 75% | 8 | 7.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 5 | 8.7s |
| hn-local-llm | tech | ✅ | ✅ | 71% | 80% | 8 | 8.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 38% | 8 | 7.1s |
| inflation | wiki | ✅ | ✅ | 73% | 100% | 7 | 9.4s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 7.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 7.0s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 4.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
