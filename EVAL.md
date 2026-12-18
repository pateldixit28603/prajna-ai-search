# Prajna benchmark

_Last run: 2026-12-18 00:59 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **83%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **93%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.3s / 7.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.6s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 3.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.5s |
| photosynthesis | wiki | ❌ | ✅ | 86% | 100% | 6 | 3.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 62% | 20% | 8 | 4.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| llm-hallucination | academic | ✅ | ✅ | 82% | 93% | 8 | 7.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 7.5s |
| vector-db | all | ✅ | ✅ | 88% | 100% | 8 | 7.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 5.4s |
| hn-local-llm | tech | ✅ | ✅ | 86% | 100% | 8 | 6.7s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.7s |
| inflation | wiki | ✅ | ✅ | 92% | 100% | 7 | 4.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| es-moon | wiki | ✅ | ✅ | 25% | 100% | 8 | 4.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 3.3s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
