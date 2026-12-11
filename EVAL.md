# Prajna benchmark

_Last run: 2026-12-11 00:59 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **93%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **14.3s / 24.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 13.1s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 14.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 15.1s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 10.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 12.2s |
| photosynthesis | wiki | ❌ | ✅ | 85% | 100% | 6 | 26.7s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 24.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 23.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 13.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 75% | 67% | 8 | 19.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 15.6s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 15.1s |
| small-lms | academic | ✅ | ✅ | 91% | 100% | 8 | 14.6s |
| vector-db | all | ✅ | ✅ | 100% | 60% | 8 | 14.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 86% | 8 | 18.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 9.5s |
| hn-local-llm | tech | ✅ | ✅ | 89% | 100% | 8 | 10.5s |
| tcp-udp | wiki | ✅ | ✅ | 31% | 75% | 8 | 10.0s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 7.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 9.9s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 16.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 18.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
