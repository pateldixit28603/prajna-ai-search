# Prajna benchmark

_Last run: 2026-12-17 17:18 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **89%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.5s / 9.9s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| photosynthesis | wiki | ✅ | ✅ | 88% | 86% | 6 | 3.9s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 29% | 8 | 7.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| llm-hallucination | academic | ✅ | ✅ | 83% | 93% | 8 | 11.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 8.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 5 | 4.5s |
| hn-local-llm | tech | ✅ | ✅ | 81% | 100% | 8 | 9.4s |
| tcp-udp | wiki | ✅ | ✅ | 86% | 67% | 8 | 4.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 5.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.3s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 3.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.5s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 4.6s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
