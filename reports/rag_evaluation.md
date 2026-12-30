# RAG Evaluation Report

## Evaluation Dataset

- 10 IT support questions
- 5 out-of-domain questions

## Results

| Metric | Result |
|---|---|
| Retrieval hit rate | 100% (10/10) |
| Out-of-domain rejection rate | 100% (5/5) |
| Average response time (final run) | 6.11 seconds |
| Automated tests | 42/42 passed |
| Service test coverage | 96.35% |

## Optimizations

- Embedding model caching with lru_cache.
- ChromaDB connection caching.
- Metadata filtering to exclude non-technical pages.
- Improved prompt instructions for grounded answers.
- Relevance threshold of 0.45 with Top-K of 5.

## Performance Comparison

| Configuration | Average response time |
|---|---|
| Original pipeline | 6.97s |
| Embedding cache | 6.66s |
| Embedding and ChromaDB cache | 3.71s |
| Final optimized pipeline | 6.11s |

Response times vary between runs due to initialization
and external API latency.

## Limitations

- The evaluation dataset is relatively small.
- A retrieval hit does not guarantee answer accuracy.
- Some generated claims and citations require manual verification.
- The handbook may contain outdated software information.
- Metadata page filtering is specific to this handbook.

## Conclusion

The system successfully retrieves relevant documentation
and rejects unrelated questions on the evaluation dataset.
Caching and metadata filtering improve pipeline efficiency
and retrieval relevance, while answer faithfulness remains
an area for further improvement.