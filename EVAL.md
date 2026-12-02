# Prajna benchmark

_Last run: 2026-12-02 15:58 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.3s / 25.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 75% | 8 | 3.8s |
| rag | all | ✅ | ✅ | 90% | 100% | 8 | 11.9s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 5.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| photosynthesis | wiki | ❌ | ✅ | 100% | 100% | 6 | 12.4s |
| gita-chapters | wiki | ✅ | ✅ | 67% | 100% | 6 | 4.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 71% | 60% | 8 | 10.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.6s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 17.6s |
| vector-db | all | ✅ | ✅ | 80% | 100% | 8 | 7.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 10.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 3.4s |
| hn-local-llm | tech | ✅ | ✅ | 71% | 100% | 8 | 25.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.8s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 30.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 6.1s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 8.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 9.7s |
| ar-moon | wiki | ✅ | ✅ | 100% | 75% | 8 | 7.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
