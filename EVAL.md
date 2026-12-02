# Prajna benchmark

_Last run: 2026-12-02 15:50 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **85%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.2s / 9.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 7 | 3.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 5.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 5.5s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 86% | 6 | 4.7s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 2.3s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 20% | 8 | 9.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 9.3s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.2s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 4.2s |
| hn-local-llm | tech | ✅ | ✅ | 87% | 92% | 8 | 7.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 8 | 3.8s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 4.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| es-moon | wiki | ✅ | ✅ | 20% | 100% | 8 | 5.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.8s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 9.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
