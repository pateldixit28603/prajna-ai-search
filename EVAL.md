# Prajna benchmark

_Last run: 2026-12-14 01:04 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **15.3s / 28.9s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 14.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 17.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 12.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 22.8s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 8 | 10.5s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 13.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 20.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 17.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 60% | 8 | 28.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 15.8s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 20.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 19.3s |
| vector-db | all | ✅ | ✅ | 93% | 100% | 8 | 28.6s |
| dense-retrieval | academic | ✅ | ✅ | 43% | 100% | 8 | 35.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 23.6s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 86% | 8 | 16.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.8s |
| inflation | wiki | ✅ | ✅ | 92% | 100% | 8 | 11.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 71% | 8 | 7.0s |
| es-moon | wiki | ✅ | ✅ | 50% | 0% | 8 | 4.1s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 8.9s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
