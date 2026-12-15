# Prajna benchmark

_Last run: 2026-12-15 16:23 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.7s / 13.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 13.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| photosynthesis | wiki | ✅ | ✅ | 90% | 78% | 8 | 8.6s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 4.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 32% | 50% | 8 | 8.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 100% | 8 | 10.6s |
| small-lms | academic | ✅ | ✅ | 100% | 89% | 8 | 8.5s |
| vector-db | all | ✅ | ✅ | 100% | 82% | 8 | 15.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 1 | 4.5s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 4.6s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 4.5s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 4.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
