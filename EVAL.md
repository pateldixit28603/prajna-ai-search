# Prajna benchmark

_Last run: 2027-01-01 01:03 UTC · mode: **NVIDIA NIM (22/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **79%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.6s / 20.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 11.6s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 14.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 19.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 4.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.0s |
| photosynthesis | wiki | ✅ | ✅ | 89% | 100% | 8 | 4.8s |
| gita-chapters | wiki | ❌ | ✅ | 50% | 100% | 8 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 31% | 50% | 8 | 8.4s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 7.4s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| vector-db | all | ✅ | ✅ | 88% | 93% | 8 | 21.3s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.4s |
| hn-rust | tech | ✅ | ✅ | 0% | – | 3 | 20.3s |
| hn-local-llm | tech | ✅ | ✅ | 85% | 91% | 8 | 19.9s |
| tcp-udp | wiki | ✅ | ✅ | 67% | 60% | 8 | 8.6s |
| inflation | wiki | ✅ | ✅ | 100% | 80% | 8 | 5.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 9.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
