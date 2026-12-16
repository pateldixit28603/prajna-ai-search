# Prajna benchmark

_Last run: 2026-12-16 01:07 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **94%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.8s / 13.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 12.1s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 7.9s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 9.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.5s |
| gita-chapters | wiki | ✅ | ❌ | 50% | 100% | 6 | 2.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 100% | 8 | 6.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 13.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 80% | 8 | 5.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 89% | 3 | 7.7s |
| hn-local-llm | tech | ✅ | ✅ | 90% | 100% | 8 | 14.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 7.2s |
| inflation | wiki | ✅ | ✅ | 91% | 100% | 8 | 11.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 6.2s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 11.1s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 6.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
