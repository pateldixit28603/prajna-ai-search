# Prajna benchmark

_Last run: 2026-12-05 19:21 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.6s / 7.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.2s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 86% | 6 | 3.3s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 25% | 8 | 5.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 100% | 8 | 7.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| vector-db | all | ✅ | ✅ | 100% | 83% | 8 | 8.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 4.6s |
| hn-local-llm | tech | ✅ | ✅ | 64% | 100% | 8 | 7.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 4.4s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 40% | 8 | 3.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.6s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
