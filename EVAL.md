# Prajna benchmark

_Last run: 2026-12-25 01:23 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **95%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.9s / 19.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 19.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 13.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 16.5s |
| rag | all | ✅ | ✅ | 82% | 100% | 8 | 12.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 5.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| photosynthesis | wiki | ✅ | ✅ | 88% | 86% | 8 | 3.6s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 78% | 29% | 8 | 6.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.7s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.4s |
| vector-db | all | ✅ | ✅ | 90% | 100% | 8 | 28.1s |
| dense-retrieval | academic | ✅ | ✅ | 92% | 92% | 8 | 9.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 7.6s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 7.1s |
| tcp-udp | wiki | ❌ | ✅ | 100% | 33% | 8 | 5.2s |
| inflation | wiki | ✅ | ✅ | 77% | 80% | 8 | 5.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
