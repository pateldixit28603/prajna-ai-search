# Prajna benchmark

_Last run: 2026-12-22 01:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **79%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.9s / 18.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 14.3s |
| rag | all | ✅ | ✅ | 88% | 53% | 8 | 19.7s |
| bm25 | wiki | ✅ | ✅ | 83% | 80% | 6 | 4.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.8s |
| photosynthesis | wiki | ✅ | ✅ | 80% | 100% | 8 | 6.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 43% | 33% | 8 | 5.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 2.6s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 18.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 15.4s |
| vector-db | all | ✅ | ✅ | 75% | 78% | 8 | 16.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 15.4s |
| hn-rust | tech | ✅ | ✅ | 88% | 57% | 8 | 16.5s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 80% | 8 | 14.8s |
| tcp-udp | wiki | ✅ | ✅ | 86% | 17% | 8 | 4.1s |
| inflation | wiki | ✅ | ✅ | 89% | 75% | 8 | 4.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 6.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
