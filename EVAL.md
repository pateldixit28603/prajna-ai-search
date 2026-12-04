# Prajna benchmark

_Last run: 2026-12-04 01:07 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **99%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.6s / 22.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 4.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 80% | 8 | 16.2s |
| rag | all | ✅ | ✅ | 91% | 100% | 8 | 18.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 6.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.6s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 93% | 6 | 8.7s |
| gita-chapters | wiki | ✅ | ✅ | 67% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 0% | 8 | 4.8s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| llm-hallucination | academic | ✅ | ✅ | 83% | 100% | 8 | 18.3s |
| small-lms | academic | ✅ | ✅ | 89% | 100% | 8 | 26.8s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 22.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 29% | 6 | 17.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 73% | 5 | 20.6s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 86% | 8 | 17.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 60% | 8 | 6.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 6.7s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 7.5s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 6.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 6.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
