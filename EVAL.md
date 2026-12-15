# Prajna benchmark

_Last run: 2026-12-15 01:13 UTC · mode: **NVIDIA NIM (19/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **97%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.5s / 8.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 7.9s |
| rag | all | ✅ | ✅ | 92% | 100% | 8 | 8.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 80% | 8 | 3.6s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 3.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 89% | 50% | 8 | 4.7s |
| hindi-gandhi | wiki | ❌ | ✅ | 100% | 100% | 8 | 1.6s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| small-lms | academic | ✅ | ✅ | 100% | 86% | 8 | 6.0s |
| vector-db | all | ✅ | ✅ | 100% | 70% | 8 | 9.1s |
| dense-retrieval | academic | ✅ | ✅ | 75% | 100% | 8 | 4.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 1 | 2.4s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 6.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 4.4s |
| inflation | wiki | ✅ | ✅ | 90% | 100% | 8 | 4.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
