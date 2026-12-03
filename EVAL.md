# Prajna benchmark

_Last run: 2026-12-03 00:57 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **89%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.8s / 8.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.1s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.8s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.6s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 2.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 86% | 50% | 8 | 5.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| vector-db | all | ✅ | ✅ | 91% | 80% | 8 | 5.6s |
| dense-retrieval | academic | ✅ | ✅ | 90% | 100% | 8 | 4.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hn-local-llm | tech | ✅ | ✅ | 84% | 94% | 8 | 10.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.0s |
| inflation | wiki | ✅ | ✅ | 90% | 100% | 7 | 6.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.8s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
