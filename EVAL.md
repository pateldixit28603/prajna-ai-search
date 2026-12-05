# Prajna benchmark

_Last run: 2026-12-05 00:58 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **91%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.5s / 9.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 4.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 1.9s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.1s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.3s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 50% | 6 | 7.0s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 7.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 100% | 50% | 8 | 6.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.5s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 86% | 8 | 7.5s |
| small-lms | academic | ✅ | ✅ | 65% | 100% | 8 | 9.5s |
| vector-db | all | ✅ | ✅ | 75% | 89% | 8 | 5.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 3 | 5.0s |
| hn-local-llm | tech | ✅ | ✅ | 69% | 91% | 8 | 10.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 60% | 8 | 3.0s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.8s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.9s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.5s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 4.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
