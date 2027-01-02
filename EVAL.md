# Prajna benchmark

_Last run: 2027-01-02 01:13 UTC · mode: **NVIDIA NIM (17/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **92%** | expected facts appear in the answer |
| Retrieval recall | **83%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **95%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.5s / 12.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 4.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.7s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 4.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| vector-db | all | ✅ | ✅ | 100% | 89% | 8 | 8.8s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 94% | 8 | 9.6s |
| hn-local-llm | tech | ✅ | ✅ | 71% | 100% | 8 | 19.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 14% | 8 | 5.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.7s |
| es-moon | wiki | ❌ | ❌ | 100% | 100% | 8 | 4.1s |
| zh-nvidia | wiki | ❌ | ❌ | 0% | – | 6 | 4.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 12.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
