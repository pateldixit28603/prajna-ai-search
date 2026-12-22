# Prajna benchmark

_Last run: 2026-12-22 18:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.3s / 9.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| rag | all | ✅ | ✅ | 78% | 43% | 8 | 6.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 3.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| photosynthesis | wiki | ✅ | ✅ | 92% | 64% | 8 | 9.5s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 25% | 8 | 6.0s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| small-lms | academic | ✅ | ✅ | 85% | 100% | 8 | 7.5s |
| vector-db | all | ✅ | ✅ | 92% | 92% | 8 | 7.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.7s |
| hn-rust | tech | ✅ | ✅ | 60% | 67% | 8 | 4.2s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.9s |
| inflation | wiki | ✅ | ✅ | 83% | 100% | 8 | 3.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.0s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 3.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
