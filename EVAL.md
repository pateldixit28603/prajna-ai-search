# Prajna benchmark

_Last run: 2026-12-13 01:08 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **81%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **98%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.7s / 10.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.6s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| bm25 | wiki | ✅ | ✅ | 86% | 100% | 2 | 6.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.0s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.5s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.1s |
| hinglish-cuda | wiki | ❌ | ❌ | 0% | – | 0 | 0.4s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 5.0s |
| llm-hallucination | academic | ✅ | ✅ | 67% | 100% | 8 | 24.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 7.2s |
| vector-db | all | ✅ | ✅ | 86% | 100% | 8 | 5.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| hn-rust | tech | ✅ | ✅ | 20% | 100% | 1 | 3.5s |
| hn-local-llm | tech | ✅ | ✅ | 62% | 100% | 8 | 10.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 6 | 2.4s |
| es-moon | wiki | ✅ | ✅ | 25% | 100% | 8 | 4.7s |
| zh-nvidia | wiki | ✅ | ❌ | 0% | – | 6 | 3.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
