# Prajna benchmark

_Last run: 2026-12-19 01:17 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **79%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **94%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **22.2s / 31.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 24.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 23.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 40.4s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 22.7s |
| bm25 | wiki | ✅ | ✅ | 86% | 100% | 2 | 24.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 23.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 6 | 21.9s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 20.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 6 | 22.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 21.7s |
| hinglish-cuda | wiki | ❌ | ❌ | 0% | – | 0 | 16.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 21.6s |
| llm-hallucination | academic | ✅ | ✅ | 88% | 100% | 8 | 22.0s |
| small-lms | academic | ✅ | ✅ | 96% | 100% | 8 | 31.1s |
| vector-db | all | ✅ | ✅ | 67% | 88% | 8 | 26.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 80% | 6 | 20.7s |
| hn-rust | tech | ✅ | ✅ | 17% | 100% | 1 | 23.9s |
| hn-local-llm | tech | ✅ | ✅ | 91% | 90% | 8 | 26.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 67% | 6 | 20.7s |
| inflation | wiki | ✅ | ✅ | 80% | 88% | 6 | 19.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 75% | 6 | 20.5s |
| es-moon | wiki | ✅ | ✅ | 67% | 100% | 8 | 22.0s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 6 | 22.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 6 | 21.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
