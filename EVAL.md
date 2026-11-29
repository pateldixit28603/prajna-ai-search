# Prajna benchmark

_Last run: 2026-11-29 19:19 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **86%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **91%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.7s / 9.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 7.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.8s |
| photosynthesis | wiki | ✅ | ✅ | 86% | 83% | 8 | 5.6s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 36% | 60% | 8 | 11.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| vector-db | all | ✅ | ✅ | 91% | 100% | 8 | 9.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 2.3s |
| hn-local-llm | tech | ✅ | ✅ | 67% | 100% | 8 | 6.9s |
| tcp-udp | wiki | ✅ | ✅ | 33% | 75% | 8 | 5.6s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.0s |
| es-moon | wiki | ✅ | ✅ | 75% | 33% | 8 | 3.7s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.0s |
| ar-moon | wiki | ✅ | ✅ | 100% | 83% | 8 | 4.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
