# Prajna benchmark

_Last run: 2026-12-08 22:30 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.2s / 9.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.6s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 5.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 80% | 8 | 3.1s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| photosynthesis | wiki | ❌ | ✅ | 91% | 90% | 6 | 4.0s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 38% | 60% | 8 | 9.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| llm-hallucination | academic | ✅ | ✅ | 80% | 100% | 8 | 7.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 7.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 2.5s |
| hn-local-llm | tech | ✅ | ✅ | 87% | 100% | 8 | 10.3s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.8s |
| inflation | wiki | ✅ | ✅ | 82% | 100% | 7 | 6.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.8s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.9s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.4s |
| ar-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
