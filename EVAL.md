# Prajna benchmark

_Last run: 2026-11-29 00:57 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **82%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **91%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.7s / 18.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 13.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 18.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 15.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.9s |
| photosynthesis | wiki | ❌ | ✅ | 86% | 83% | 6 | 16.8s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 86% | 6 | 7.0s |
| hinglish-cuda | wiki | ✅ | ✅ | 50% | 20% | 8 | 5.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 9.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| vector-db | all | ✅ | ✅ | 100% | 91% | 8 | 109.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| hn-local-llm | tech | ✅ | ✅ | 68% | 100% | 8 | 4.3s |
| tcp-udp | wiki | ✅ | ✅ | 53% | 62% | 8 | 5.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.3s |
| es-moon | wiki | ✅ | ✅ | 33% | 100% | 8 | 3.1s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.1s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 5.6s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
