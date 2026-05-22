# Lesson 13 — Containers for AI

## Metrics

| Метрика | Naive | Multi-stage |
|---|---|---|
| Image size | 1.88 GB | 334 MB |
| Build time | 37s | 38s |
| Rebuild after code change | 25s | 2.3s |
| Cold start (до `/health=ok`) | ~5.5s | ~5.5s |
