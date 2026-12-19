# Prajna benchmark

_Last run: 2026-12-19 16:16 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **78%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **92%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **19.8s / 25.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 18.6s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 19.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 21.3s |
| rag | all | ✅ | ✅ | 78% | 14% | 8 | 23.8s |
| bm25 | wiki | ✅ | ✅ | 86% | 100% | 2 | 18.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 18.1s |
| photosynthesis | wiki | ✅ | ✅ | 67% | 100% | 6 | 24.0s |
| gita-chapters | wiki | ✅ | ✅ | 83% | 100% | 6 | 25.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 6 | 20.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 19.9s |
| hinglish-cuda | wiki | ❌ | ❌ | 0% | – | 0 | 16.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 17.4s |
| llm-hallucination | academic | ✅ | ✅ | 89% | 100% | 8 | 20.7s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 22.1s |
| vector-db | all | ✅ | ✅ | 92% | 100% | 8 | 24.0s |
| dense-retrieval | academic | ✅ | ✅ | 88% | 100% | 6 | 20.8s |
| hn-rust | tech | ✅ | ✅ | 67% | 100% | 1 | 27.5s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 23.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 6 | 18.9s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 6 | 19.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 6 | 18.4s |
| es-moon | wiki | ✅ | ❌ | 33% | 100% | 8 | 19.0s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 6 | 19.7s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 6 | 17.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
