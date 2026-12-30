# Prajna benchmark

_Last run: 2026-12-30 01:23 UTC · mode: **NVIDIA NIM (22/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.6s / 9.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.6s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 67% | 8 | 3.2s |
| rag | all | ✅ | ✅ | 100% | 71% | 8 | 4.3s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 3.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 7 | 2.7s |
| photosynthesis | wiki | ✅ | ✅ | 67% | 100% | 8 | 3.7s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 67% | 6 | 4.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| hinglish-cuda | wiki | ❌ | ❌ | 0% | – | 0 | 2.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 5.4s |
| llm-hallucination | academic | ✅ | ✅ | 91% | 100% | 8 | 10.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 7.8s |
| vector-db | all | ✅ | ✅ | 92% | 91% | 8 | 7.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 80% | 8 | 4.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| hn-local-llm | tech | ✅ | ✅ | 87% | 100% | 8 | 7.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 3.5s |
| inflation | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.5s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.6s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
