# Prajna benchmark

_Last run: 2026-12-31 19:00 UTC · mode: **NVIDIA NIM (23/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **83%** | expected facts appear in retrieved sources |
| Citation coverage | **84%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.7s / 9.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ❌ | ❌ | 0% | – | 0 | 8.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.6s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.0s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 92% | 8 | 5.5s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 12.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 4.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.0s |
| hinglish-cuda | wiki | ✅ | ✅ | 71% | 20% | 8 | 9.1s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 5.2s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 75% | 8 | 5.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| vector-db | all | ✅ | ✅ | 92% | 73% | 8 | 7.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.2s |
| hn-rust | tech | ✅ | ✅ | 67% | 83% | 8 | 6.5s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 60% | 8 | 7.7s |
| tcp-udp | wiki | ✅ | ✅ | 88% | 29% | 8 | 4.6s |
| inflation | wiki | ✅ | ✅ | 88% | 100% | 8 | 6.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.8s |
| es-moon | wiki | ✅ | ❌ | 40% | 100% | 6 | 7.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.6s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 6 | 3.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
