# Prajna benchmark

_Last run: 2026-12-03 13:35 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **85%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.3s / 10.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 6.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 91% | 6 | 7.3s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 6.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 89% | 25% | 8 | 8.0s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 83% | 8 | 5.6s |
| small-lms | academic | ✅ | ✅ | 92% | 100% | 8 | 18.0s |
| vector-db | all | ✅ | ✅ | 100% | 83% | 8 | 10.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 3.6s |
| hn-local-llm | tech | ✅ | ✅ | 67% | 88% | 8 | 9.3s |
| tcp-udp | wiki | ✅ | ✅ | 80% | 50% | 8 | 2.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 5.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.8s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.6s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 4.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
