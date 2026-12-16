# Prajna benchmark

_Last run: 2026-12-16 00:58 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **95%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.7s / 14.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.5s |
| rag | all | ✅ | ✅ | 92% | 91% | 8 | 9.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 5 | 3.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 60% | 8 | 8.8s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 1.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 40% | 8 | 5.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| llm-hallucination | academic | ✅ | ✅ | 50% | 100% | 8 | 6.1s |
| small-lms | academic | ✅ | ✅ | 95% | 100% | 8 | 10.3s |
| vector-db | all | ✅ | ✅ | 90% | 78% | 8 | 8.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 4 | 4.5s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 9.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 3.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 37.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 14.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
