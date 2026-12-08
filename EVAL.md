# Prajna benchmark

_Last run: 2026-12-08 00:54 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.7s / 6.4s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.1s |
| everest | wiki | ✅ | ✅ | 80% | 100% | 6 | 6.4s |
| photosynthesis | wiki | ❌ | ✅ | 88% | 86% | 6 | 2.6s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| llm-hallucination | academic | ✅ | ✅ | 60% | 100% | 8 | 7.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| vector-db | all | ✅ | ✅ | 83% | 70% | 8 | 5.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 75% | 6 | 2.4s |
| hn-local-llm | tech | ✅ | ✅ | 78% | 100% | 8 | 4.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| inflation | wiki | ✅ | ✅ | 100% | 80% | 7 | 5.7s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 40% | 8 | 6.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 2.2s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.7s |
| ar-moon | wiki | ✅ | ✅ | 67% | 100% | 8 | 3.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
