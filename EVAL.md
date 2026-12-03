# Prajna benchmark

_Last run: 2026-12-03 03:52 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **92%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **2.7s / 6.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 1.6s |
| photosynthesis | wiki | ❌ | ✅ | 80% | 100% | 6 | 3.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 20% | 8 | 3.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 83% | 8 | 4.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| vector-db | all | ✅ | ✅ | 83% | 70% | 8 | 6.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 5 | 2.2s |
| hn-local-llm | tech | ✅ | ✅ | 76% | 100% | 8 | 7.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.7s |
| es-moon | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.6s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
