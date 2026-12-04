# Prajna benchmark

_Last run: 2026-12-04 16:47 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **92%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.3s / 14.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 89% | 6 | 3.2s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 60% | 8 | 4.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.8s |
| llm-hallucination | academic | ✅ | ✅ | 87% | 85% | 8 | 6.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| vector-db | all | ✅ | ✅ | 89% | 100% | 8 | 12.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 86% | 8 | 5.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 2.3s |
| hn-local-llm | tech | ✅ | ✅ | 90% | 100% | 8 | 12.5s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 14.4s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 2.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 21.1s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.5s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
