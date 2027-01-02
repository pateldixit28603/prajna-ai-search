# Prajna benchmark

_Last run: 2027-01-02 01:02 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **96%** | expected facts appear in retrieved sources |
| Citation coverage | **85%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **74%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.5s / 17.9s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 12.0s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 3.4s |
| rag | all | ✅ | ✅ | 100% | 50% | 8 | 9.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.3s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 60% | 8 | 4.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 42% | 50% | 8 | 16.1s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 0% | 8 | 3.3s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.6s |
| vector-db | all | ✅ | ✅ | 100% | 62% | 8 | 17.9s |
| dense-retrieval | academic | ✅ | ✅ | 85% | 100% | 8 | 9.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 16.2s |
| hn-local-llm | tech | ✅ | ✅ | 42% | 40% | 8 | 19.3s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 8.6s |
| inflation | wiki | ✅ | ✅ | 100% | 75% | 8 | 2.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 80% | 6 | 17.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 4.7s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.4s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 8.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
