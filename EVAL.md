# Prajna benchmark

_Last run: 2026-12-16 05:11 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **87%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.0s / 11.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| rag | all | ✅ | ✅ | 92% | 91% | 8 | 10.6s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 9.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 10.1s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 8 | 6.3s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 20% | 8 | 4.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 11.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 6.7s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 100% | 8 | 8.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 60% | 8 | 10.1s |
| inflation | wiki | ✅ | ✅ | 88% | 100% | 8 | 7.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 8.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 11.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 11.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
