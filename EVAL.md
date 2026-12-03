# Prajna benchmark

_Last run: 2026-12-03 02:02 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **81%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.9s / 18.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 10.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 5.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 5.5s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 6 | 2.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 67% | 8 | 2.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 50% | 8 | 3.8s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 33% | 8 | 14.7s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 11.8s |
| vector-db | all | ✅ | ✅ | 100% | 92% | 8 | 18.1s |
| dense-retrieval | academic | ✅ | ✅ | 83% | 80% | 8 | 21.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 5 | 14.5s |
| hn-local-llm | tech | ✅ | ✅ | 86% | 92% | 8 | 18.3s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 20% | 8 | 4.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.7s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
