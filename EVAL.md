# Prajna benchmark

_Last run: 2026-12-07 20:13 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.0s / 7.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 7.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| rag | all | ✅ | ✅ | 91% | 100% | 8 | 7.3s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 4 | 3.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| photosynthesis | wiki | ❌ | ✅ | 91% | 70% | 6 | 3.8s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 89% | 62% | 8 | 5.8s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.6s |
| llm-hallucination | academic | ✅ | ✅ | 88% | 100% | 8 | 6.9s |
| small-lms | academic | ✅ | ✅ | 92% | 100% | 8 | 6.2s |
| vector-db | all | ✅ | ✅ | 89% | 88% | 8 | 5.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 6 | 6.6s |
| hn-rust | tech | ✅ | ✅ | 100% | 75% | 5 | 3.1s |
| hn-local-llm | tech | ✅ | ✅ | 85% | 65% | 8 | 20.6s |
| tcp-udp | wiki | ✅ | ✅ | 43% | 83% | 8 | 5.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| es-moon | wiki | ✅ | ✅ | 75% | 0% | 8 | 2.5s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |
| ar-moon | wiki | ✅ | ✅ | 60% | 83% | 8 | 4.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
