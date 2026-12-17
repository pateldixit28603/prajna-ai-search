# Prajna benchmark

_Last run: 2026-12-17 01:01 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.6s / 25.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.7s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.6s |
| photosynthesis | wiki | ❌ | ✅ | 88% | 100% | 6 | 7.6s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.1s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 20% | 8 | 5.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| llm-hallucination | academic | ✅ | ✅ | 79% | 100% | 8 | 6.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 25.5s |
| vector-db | all | ✅ | ✅ | 91% | 90% | 8 | 24.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 5 | 7.5s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 100% | 8 | 11.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 8.1s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 15.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 23.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 33% | 8 | 20.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 25.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 19.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
