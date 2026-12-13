# Prajna benchmark

_Last run: 2026-12-13 01:01 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **78%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **95%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.2s / 20.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.7s |
| transformer-paper | all | ✅ | ✅ | 67% | 100% | 8 | 3.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.1s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 46% | 50% | 8 | 6.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.3s |
| llm-hallucination | academic | ✅ | ✅ | 89% | 94% | 8 | 17.1s |
| small-lms | academic | ✅ | ✅ | 88% | 100% | 8 | 14.6s |
| vector-db | all | ✅ | ✅ | 77% | 100% | 8 | 25.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 6 | 20.0s |
| hn-rust | tech | ✅ | ✅ | 20% | 100% | 1 | 13.6s |
| hn-local-llm | tech | ✅ | ✅ | 67% | 100% | 8 | 18.3s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 6 | 18.9s |
| inflation | wiki | ✅ | ✅ | 88% | 100% | 6 | 4.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.1s |
| es-moon | wiki | ✅ | ✅ | 50% | 100% | 8 | 4.7s |
| zh-nvidia | wiki | ❌ | ❌ | 0% | – | 6 | 7.8s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 6 | 19.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
