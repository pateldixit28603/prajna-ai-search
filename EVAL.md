# Prajna benchmark

_Last run: 2026-12-14 00:53 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **97%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.4s / 11.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 11.3s |
| bm25 | wiki | ✅ | ✅ | 67% | 100% | 6 | 4.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 60% | 8 | 5.5s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 5.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.5s |
| hinglish-cuda | wiki | ✅ | ✅ | 89% | 12% | 8 | 9.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 10.5s |
| small-lms | academic | ✅ | ✅ | 88% | 100% | 8 | 14.0s |
| vector-db | all | ✅ | ✅ | 83% | 90% | 8 | 10.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 75% | 5 | 3.9s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 38% | 8 | 3.8s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.5s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
