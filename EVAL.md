# Prajna benchmark

_Last run: 2026-12-16 20:24 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.4s / 9.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 5.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| photosynthesis | wiki | ❌ | ✅ | 89% | 100% | 6 | 10.4s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 5.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 33% | 8 | 6.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 78% | 8 | 4.2s |
| small-lms | academic | ✅ | ✅ | 94% | 94% | 8 | 9.8s |
| vector-db | all | ✅ | ✅ | 75% | 89% | 8 | 8.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 3.7s |
| hn-local-llm | tech | ✅ | ✅ | 82% | 100% | 8 | 9.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.0s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 6.7s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 5.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.1s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
