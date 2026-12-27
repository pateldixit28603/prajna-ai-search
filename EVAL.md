# Prajna benchmark

_Last run: 2026-12-27 01:22 UTC · mode: **NVIDIA NIM (22/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.3s / 7.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 20.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| rag | all | ✅ | ✅ | 82% | 100% | 8 | 7.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 3.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 100% | 8 | 3.9s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 0% | 8 | 5.3s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 2.2s |
| llm-hallucination | academic | ✅ | ✅ | 87% | 100% | 8 | 6.3s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| vector-db | all | ✅ | ✅ | 67% | 67% | 8 | 4.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 78% | 8 | 6.0s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.1s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
