# Prajna benchmark

_Last run: 2026-12-27 01:11 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **79%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.7s / 12.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| rag | all | ✅ | ✅ | 89% | 62% | 8 | 6.6s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 4.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.2s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 89% | 8 | 4.2s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 20% | 0% | 8 | 6.8s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 2.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| vector-db | all | ✅ | ✅ | 77% | 100% | 8 | 12.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 60% | 8 | 3.8s |
| hn-local-llm | tech | ✅ | ✅ | 82% | 100% | 8 | 12.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.7s |
| inflation | wiki | ✅ | ✅ | 89% | 62% | 8 | 7.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.4s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
