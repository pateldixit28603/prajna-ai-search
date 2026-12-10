# Prajna benchmark

_Last run: 2026-12-10 00:58 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **87%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.7s / 11.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 5.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.6s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 5.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.8s |
| photosynthesis | wiki | ❌ | ✅ | 80% | 88% | 6 | 8.4s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 4.1s |
| taj-mahal | wiki | ✅ | ✅ | 80% | 100% | 8 | 6.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 78% | 43% | 8 | 9.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| llm-hallucination | academic | ✅ | ✅ | 87% | 100% | 8 | 12.4s |
| small-lms | academic | ✅ | ✅ | 100% | 86% | 8 | 10.1s |
| vector-db | all | ✅ | ✅ | 100% | 73% | 8 | 11.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.9s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 4.9s |
| hn-local-llm | tech | ✅ | ✅ | 92% | 100% | 8 | 11.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 7.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 4.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 5.8s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 6.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
