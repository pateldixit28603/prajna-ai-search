# Prajna benchmark

_Last run: 2027-01-01 19:03 UTC · mode: **NVIDIA NIM (23/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **92%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **78%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.8s / 16.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ❌ | ❌ | 0% | – | 0 | 7.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 16.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 67% | 8 | 24.3s |
| rag | all | ✅ | ✅ | 100% | 62% | 8 | 13.6s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 4 | 3.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 8 | 4.6s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 25% | 8 | 12.5s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 4.4s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 8.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 16.3s |
| vector-db | all | ✅ | ✅ | 100% | 80% | 8 | 8.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.1s |
| hn-rust | tech | ✅ | ✅ | 80% | 75% | 8 | 7.5s |
| hn-local-llm | tech | ✅ | ✅ | 86% | 94% | 8 | 15.3s |
| tcp-udp | wiki | ❌ | ✅ | 100% | 33% | 8 | 2.7s |
| inflation | wiki | ✅ | ✅ | 90% | 100% | 8 | 7.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
