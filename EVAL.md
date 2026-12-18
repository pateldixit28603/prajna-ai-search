# Prajna benchmark

_Last run: 2026-12-18 16:54 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **85%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.8s / 9.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.7s |
| photosynthesis | wiki | ❌ | ✅ | 73% | 62% | 6 | 7.0s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 0% | 8 | 8.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| llm-hallucination | academic | ✅ | ✅ | 78% | 95% | 8 | 10.6s |
| small-lms | academic | ✅ | ✅ | 83% | 100% | 8 | 9.8s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| dense-retrieval | academic | ✅ | ✅ | 88% | 100% | 8 | 7.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 6.7s |
| hn-local-llm | tech | ✅ | ✅ | 93% | 100% | 8 | 9.8s |
| tcp-udp | wiki | ✅ | ✅ | 88% | 57% | 8 | 5.6s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.3s |
| es-moon | wiki | ✅ | ✅ | 33% | 100% | 8 | 4.6s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.4s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
