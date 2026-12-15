# Prajna benchmark

_Last run: 2026-12-15 08:47 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.2s / 11.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 3.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.1s |
| photosynthesis | wiki | ✅ | ✅ | 83% | 90% | 8 | 5.4s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.5s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 43% | 8 | 5.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| small-lms | academic | ✅ | ✅ | 91% | 100% | 8 | 11.4s |
| vector-db | all | ✅ | ✅ | 82% | 89% | 8 | 13.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 50% | 7 | 3.8s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| tcp-udp | wiki | ❌ | ✅ | 67% | 50% | 8 | 4.4s |
| inflation | wiki | ✅ | ✅ | 88% | 100% | 8 | 4.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 3.9s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 3.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
