# Prajna benchmark

_Last run: 2026-12-30 01:13 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.1s / 18.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 75% | 8 | 16.0s |
| rag | all | ✅ | ✅ | 100% | 92% | 8 | 8.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 2.5s |
| everest | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.6s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 18% | 50% | 8 | 6.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 3.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 15.6s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 19.4s |
| vector-db | all | ✅ | ✅ | 80% | 100% | 8 | 18.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 86% | 8 | 13.3s |
| hn-local-llm | tech | ✅ | ✅ | 82% | 100% | 8 | 13.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 3.3s |
| inflation | wiki | ✅ | ✅ | 100% | 88% | 8 | 5.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 1.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.4s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
