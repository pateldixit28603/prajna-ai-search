# Prajna benchmark

_Last run: 2026-12-15 16:44 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **97%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.2s / 18.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 6.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 7.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 40% | 8 | 7.0s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 100% | 8 | 7.4s |
| small-lms | academic | ✅ | ✅ | 100% | 83% | 8 | 7.7s |
| vector-db | all | ✅ | ✅ | 100% | 67% | 8 | 14.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 11.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 11.2s |
| hn-local-llm | tech | ✅ | ✅ | 86% | 100% | 8 | 18.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 12.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 25.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
