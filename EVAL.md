# Prajna benchmark

_Last run: 2026-12-07 00:54 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.7s / 6.9s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| photosynthesis | wiki | ❌ | ✅ | 90% | 100% | 6 | 3.8s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 17% | 0% | 8 | 5.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 86% | 8 | 5.8s |
| small-lms | academic | ✅ | ✅ | 94% | 100% | 8 | 6.9s |
| vector-db | all | ✅ | ✅ | 80% | 100% | 8 | 6.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.6s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 3.1s |
| hn-local-llm | tech | ✅ | ✅ | 93% | 100% | 8 | 8.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 3.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 3.1s |
| ar-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
