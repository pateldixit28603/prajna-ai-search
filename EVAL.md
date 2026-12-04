# Prajna benchmark

_Last run: 2026-12-04 16:38 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **86%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.5s / 9.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 60% | 8 | 3.8s |
| rag | all | ✅ | ✅ | 92% | 100% | 8 | 4.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.1s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 6 | 7.7s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 3.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 27% | 25% | 8 | 6.5s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.4s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 83% | 8 | 5.6s |
| small-lms | academic | ✅ | ✅ | 83% | 100% | 8 | 6.0s |
| vector-db | all | ✅ | ✅ | 83% | 90% | 8 | 7.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| hn-local-llm | tech | ✅ | ✅ | 82% | 93% | 8 | 9.4s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 8.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 3.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.3s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 3.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
