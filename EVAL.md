# Prajna benchmark

_Last run: 2026-12-04 19:50 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **78%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.8s / 8.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 4 | 2.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.7s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 91% | 6 | 4.4s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 2.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 88% | 0% | 8 | 4.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 83% | 8 | 4.4s |
| small-lms | academic | ✅ | ✅ | 89% | 94% | 8 | 6.9s |
| vector-db | all | ✅ | ✅ | 90% | 89% | 8 | 5.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 6 | 18.7s |
| hn-rust | tech | ✅ | ✅ | 86% | 67% | 5 | 4.2s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 91% | 8 | 6.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.8s |
| inflation | wiki | ✅ | ✅ | 83% | 100% | 8 | 2.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 8.8s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.9s |
| ar-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 6.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
