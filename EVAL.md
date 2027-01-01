# Prajna benchmark

_Last run: 2027-01-01 01:13 UTC · mode: **NVIDIA NIM (23/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.3s / 16.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 14.3s |
| rag | all | ✅ | ✅ | 100% | 85% | 8 | 16.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 2.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.5s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 83% | 20% | 8 | 4.7s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 1.7s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 8.7s |
| small-lms | academic | ✅ | ✅ | 88% | 100% | 8 | 5.3s |
| vector-db | all | ✅ | ✅ | 100% | 38% | 8 | 4.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| hn-local-llm | tech | ✅ | ✅ | 89% | 100% | 8 | 17.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 2.3s |
| inflation | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.9s |
| zh-nvidia | wiki | ✅ | ❌ | 0% | – | 6 | 1.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
