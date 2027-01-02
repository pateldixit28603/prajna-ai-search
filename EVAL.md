# Prajna benchmark

_Last run: 2027-01-02 01:24 UTC · mode: **NVIDIA NIM (18/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **92%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **87%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.4s / 10.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| bm25 | wiki | ✅ | ✅ | 88% | 100% | 2 | 5.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| photosynthesis | wiki | ✅ | ✅ | 50% | 100% | 8 | 3.8s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.7s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 25% | 8 | 14.0s |
| hindi-gandhi | wiki | ❌ | ❌ | 100% | 100% | 6 | 4.5s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 4.4s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 75% | 8 | 8.2s |
| tcp-udp | wiki | ❌ | ✅ | 67% | 50% | 8 | 3.0s |
| inflation | wiki | ✅ | ✅ | 82% | 78% | 8 | 7.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.5s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 5.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 75% | 8 | 4.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
