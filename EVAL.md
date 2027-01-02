# Prajna benchmark

_Last run: 2027-01-02 01:35 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **96%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **83%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.1s / 11.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.2s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 9.1s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.0s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 9.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| photosynthesis | wiki | ✅ | ✅ | 75% | 83% | 8 | 4.4s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 86% | 17% | 8 | 7.0s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 4.2s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 9.0s |
| vector-db | all | ✅ | ✅ | 80% | 75% | 8 | 8.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 91% | 8 | 13.6s |
| hn-rust | tech | ✅ | ✅ | 100% | 83% | 8 | 3.8s |
| hn-local-llm | tech | ✅ | ✅ | 94% | 100% | 8 | 11.5s |
| tcp-udp | wiki | ❌ | ✅ | 100% | 33% | 8 | 4.0s |
| inflation | wiki | ✅ | ✅ | 90% | 100% | 6 | 4.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 1.8s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.1s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
