# Prajna benchmark

_Last run: 2026-12-14 02:37 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.8s / 18.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 10.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 2.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| photosynthesis | wiki | ✅ | ✅ | 83% | 100% | 8 | 3.0s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| llm-hallucination | academic | ✅ | ✅ | 68% | 100% | 6 | 17.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 17.0s |
| vector-db | all | ✅ | ✅ | 92% | 91% | 8 | 18.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 83% | 6 | 15.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 15.3s |
| hn-local-llm | tech | ✅ | ✅ | 81% | 77% | 8 | 18.5s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.9s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.7s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
