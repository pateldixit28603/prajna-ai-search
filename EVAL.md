# Prajna benchmark

_Last run: 2026-12-11 01:55 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.6s / 26.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 5.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 86% | 6 | 5.3s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 5.7s |
| taj-mahal | wiki | ✅ | ✅ | 83% | 100% | 8 | 6.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 80% | 6 | 5.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 0% | 8 | 7.2s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 8.7s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 12.3s |
| vector-db | all | ✅ | ✅ | 89% | 88% | 8 | 9.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 50% | 6 | 10.6s |
| hn-local-llm | tech | ✅ | ✅ | 85% | 100% | 8 | 16.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 26.6s |
| inflation | wiki | ✅ | ✅ | 100% | 75% | 7 | 27.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 80% | 8 | 14.6s |
| es-moon | wiki | ✅ | ✅ | 33% | 100% | 8 | 6.2s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 7.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
