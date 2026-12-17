# Prajna benchmark

_Last run: 2026-12-17 01:11 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **86%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.5s / 38.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 11.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 12.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 12.1s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 11.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| photosynthesis | wiki | ❌ | ✅ | 86% | 83% | 6 | 5.2s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 4.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 25% | 33% | 6 | 4.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.3s |
| llm-hallucination | academic | ✅ | ✅ | 83% | 93% | 8 | 16.8s |
| small-lms | academic | ✅ | ✅ | 93% | 100% | 8 | 38.2s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 3.4s |
| hn-local-llm | tech | ✅ | ✅ | 81% | 100% | 8 | 61.9s |
| tcp-udp | wiki | ✅ | ✅ | 83% | 60% | 6 | 10.4s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.7s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.6s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
