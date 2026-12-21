# Prajna benchmark

_Last run: 2026-12-21 20:26 UTC · mode: **NVIDIA NIM (22/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **88%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.5s / 10.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| rag | all | ✅ | ✅ | 100% | 50% | 8 | 16.0s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 3.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 8 | 10.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 50% | 8 | 8.4s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 2.4s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| small-lms | academic | ✅ | ✅ | 80% | 100% | 8 | 8.1s |
| vector-db | all | ✅ | ✅ | 100% | 44% | 8 | 7.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| hn-rust | tech | ❌ | ❌ | 0% | – | 0 | 1.8s |
| hn-local-llm | tech | ✅ | ✅ | 83% | 100% | 8 | 6.7s |
| tcp-udp | wiki | ❌ | ✅ | 100% | 33% | 8 | 3.1s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.0s |
| zh-nvidia | wiki | ❌ | ✅ | 0% | – | 8 | 0.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 0.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
