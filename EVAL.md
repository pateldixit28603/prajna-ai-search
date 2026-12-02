# Prajna benchmark

_Last run: 2026-12-02 00:56 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **96%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **93%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.8s / 8.6s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 4.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.5s |
| photosynthesis | wiki | ❌ | ✅ | 100% | 100% | 6 | 3.2s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 85% | 27% | 8 | 6.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| small-lms | academic | ✅ | ✅ | 86% | 100% | 8 | 8.6s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 11.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.9s |
| hn-rust | tech | ✅ | ✅ | 50% | 100% | 5 | 3.6s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.1s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| es-moon | wiki | ✅ | ✅ | 40% | 50% | 8 | 3.8s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.9s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
