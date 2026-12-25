# Prajna benchmark

_Last run: 2026-12-25 01:11 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **75%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.6s / 22.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 15.7s |
| rag | all | ✅ | ✅ | 100% | 50% | 8 | 15.3s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 4.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| photosynthesis | wiki | ✅ | ✅ | 89% | 62% | 8 | 6.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 17% | 0% | 8 | 5.8s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 9.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 15.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 24.4s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 22.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 14.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 80% | 8 | 14.9s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 19.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 5.2s |
| inflation | wiki | ✅ | ✅ | 67% | 80% | 8 | 7.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.1s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 7.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
