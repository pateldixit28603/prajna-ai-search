# Prajna benchmark

_Last run: 2026-12-28 21:41 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.0s / 14.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 19.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 14.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 4.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| gita-chapters | wiki | ✅ | ✅ | 50% | 100% | 8 | 3.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 50% | 8 | 12.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 2.8s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| small-lms | academic | ✅ | ✅ | 94% | 100% | 8 | 9.5s |
| vector-db | all | ✅ | ✅ | 67% | 86% | 8 | 10.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 11.2s |
| hn-rust | tech | ✅ | ✅ | 80% | 100% | 8 | 4.8s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 3.1s |
| inflation | wiki | ✅ | ✅ | 80% | 88% | 8 | 6.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.8s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 4.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
