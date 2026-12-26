# Prajna benchmark

_Last run: 2026-12-26 01:06 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.9s / 15.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 19.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 15.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| rag | all | ✅ | ✅ | 94% | 93% | 8 | 11.1s |
| bm25 | wiki | ✅ | ✅ | 71% | 80% | 6 | 4.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.3s |
| photosynthesis | wiki | ✅ | ✅ | 88% | 100% | 8 | 14.8s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 25% | 100% | 8 | 4.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| llm-hallucination | academic | ✅ | ✅ | 71% | 100% | 8 | 8.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| vector-db | all | ✅ | ✅ | 100% | 71% | 8 | 5.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 83% | 8 | 5.4s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 8.0s |
| tcp-udp | wiki | ✅ | ✅ | 43% | 17% | 8 | 5.0s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.9s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
