# Prajna benchmark

_Last run: 2026-12-10 01:10 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **78%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.1s / 16.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 67.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 5.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.6s |
| photosynthesis | wiki | ❌ | ✅ | 75% | 67% | 6 | 9.9s |
| gita-chapters | wiki | ✅ | ✅ | 75% | 33% | 6 | 5.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 17% | 8 | 6.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| llm-hallucination | academic | ✅ | ✅ | 80% | 100% | 8 | 9.2s |
| small-lms | academic | ✅ | ✅ | 92% | 100% | 8 | 7.9s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 7.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| hn-local-llm | tech | ✅ | ✅ | 86% | 100% | 8 | 16.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 38% | 8 | 8.1s |
| inflation | wiki | ✅ | ✅ | 100% | 90% | 7 | 7.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.9s |
| es-moon | wiki | ✅ | ✅ | 75% | 0% | 8 | 6.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 7.5s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
