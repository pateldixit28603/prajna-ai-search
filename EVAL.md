# Prajna benchmark

_Last run: 2026-12-31 01:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **77%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.0s / 22.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 80% | 8 | 15.8s |
| rag | all | ✅ | ✅ | 100% | 80% | 8 | 6.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 5.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.1s |
| photosynthesis | wiki | ✅ | ✅ | 83% | 100% | 8 | 3.1s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 4.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 64% | 57% | 8 | 10.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 16.7s |
| small-lms | academic | ✅ | ✅ | 91% | 100% | 8 | 39.2s |
| vector-db | all | ✅ | ✅ | 100% | 90% | 8 | 19.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 94% | 8 | 22.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 50% | 8 | 18.6s |
| hn-local-llm | tech | ✅ | ✅ | 92% | 67% | 8 | 21.3s |
| tcp-udp | wiki | ✅ | ✅ | 33% | 20% | 8 | 9.4s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 1.8s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
