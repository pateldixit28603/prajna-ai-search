# Prajna benchmark

_Last run: 2027-01-01 01:35 UTC · mode: **NVIDIA NIM (23/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **77%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.1s / 9.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| rag | all | ✅ | ✅ | 100% | 88% | 8 | 6.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 82% | 8 | 4.7s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 38% | 40% | 8 | 11.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| small-lms | academic | ✅ | ✅ | 85% | 100% | 8 | 4.7s |
| vector-db | all | ✅ | ✅ | 100% | 67% | 8 | 6.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 3.8s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| tcp-udp | wiki | ✅ | ✅ | 43% | 17% | 8 | 4.8s |
| inflation | wiki | ✅ | ✅ | 75% | 89% | 8 | 7.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 1.8s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.3s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 1.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
