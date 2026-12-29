# Prajna benchmark

_Last run: 2026-12-29 01:23 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **89%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.6s / 11.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 17.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 75% | 8 | 8.0s |
| rag | all | ✅ | ✅ | 92% | 92% | 8 | 5.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 5.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| photosynthesis | wiki | ✅ | ✅ | 83% | 100% | 8 | 4.6s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 8 | 6.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 50% | 83% | 8 | 7.4s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 50% | 8 | 2.3s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 8.3s |
| small-lms | academic | ✅ | ✅ | 82% | 100% | 8 | 11.6s |
| vector-db | all | ✅ | ✅ | 74% | 100% | 8 | 7.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 71% | 8 | 5.6s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 100% | 8 | 7.3s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 5.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.1s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.1s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
