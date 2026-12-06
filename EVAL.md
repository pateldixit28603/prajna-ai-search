# Prajna benchmark

_Last run: 2026-12-06 19:23 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **89%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.5s / 11.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.1s |
| photosynthesis | wiki | ❌ | ✅ | 89% | 100% | 6 | 5.0s |
| gita-chapters | wiki | ✅ | ✅ | 50% | 100% | 6 | 3.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.0s |
| hinglish-cuda | wiki | ✅ | ✅ | 88% | 29% | 8 | 4.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| vector-db | all | ✅ | ✅ | 77% | 80% | 8 | 5.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 10.2s |
| hn-local-llm | tech | ✅ | ✅ | 80% | 100% | 8 | 31.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 11.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 10.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 40% | 8 | 6.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 5.1s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
