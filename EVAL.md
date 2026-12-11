# Prajna benchmark

_Last run: 2026-12-11 01:46 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.6s / 12.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 7.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.3s |
| photosynthesis | wiki | ❌ | ✅ | 67% | 88% | 6 | 11.6s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 5.7s |
| taj-mahal | wiki | ✅ | ✅ | 83% | 100% | 8 | 10.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 0% | 8 | 10.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 50% | 8 | 7.9s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 100% | 8 | 11.3s |
| small-lms | academic | ✅ | ✅ | 91% | 100% | 8 | 5.8s |
| vector-db | all | ✅ | ✅ | 100% | 80% | 8 | 7.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 6.7s |
| hn-local-llm | tech | ✅ | ✅ | 85% | 100% | 8 | 9.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.5s |
| inflation | wiki | ✅ | ✅ | 83% | 100% | 7 | 4.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| es-moon | wiki | ✅ | ✅ | 67% | 100% | 8 | 13.1s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 12.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 12.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
