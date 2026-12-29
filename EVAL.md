# Prajna benchmark

_Last run: 2026-12-29 19:05 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **8.2s / 22.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 14.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 22.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 12.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 5 | 9.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 75% | 8 | 4.9s |
| gita-chapters | wiki | ✅ | ❌ | 33% | 100% | 6 | 8.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 0% | – | 8 | 14.8s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 4.0s |
| llm-hallucination | academic | ✅ | ✅ | 94% | 100% | 8 | 24.6s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 11.1s |
| vector-db | all | ✅ | ✅ | 90% | 89% | 8 | 20.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 17.9s |
| hn-local-llm | tech | ✅ | ✅ | 94% | 100% | 8 | 21.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 16.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 3.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
