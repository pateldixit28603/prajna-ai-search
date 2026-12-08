# Prajna benchmark

_Last run: 2026-12-08 00:37 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.3s / 8.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 5.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.2s |
| photosynthesis | wiki | ✅ | ✅ | 77% | 80% | 6 | 8.5s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 3.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 25% | 8 | 7.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| vector-db | all | ✅ | ✅ | 100% | 69% | 8 | 7.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 67% | 6 | 3.0s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 88% | 8 | 8.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.9s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 5.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.6s |
| es-moon | wiki | ✅ | ✅ | 50% | 50% | 8 | 7.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.6s |
| ar-moon | wiki | ✅ | ✅ | 80% | 75% | 8 | 6.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
