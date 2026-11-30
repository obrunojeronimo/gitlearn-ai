# Historical benchmark results

These values describe the prior local experiments supplied with the project history. They are not a fresh run in the V1 application and are not an evaluation of current GitHub search quality.

## Embedding and text processing experiment

- Initial collection: 30 repositories; 29 READMEs recovered.
- Processed: 822 chunks and 822 embeddings with 384 dimensions.
- Embedding normalization was validated.
- Processing took 50.15 seconds.
- 23 chunks were found above the model's 512-token limit.

The current application uses tokenizer-aware chunks. The historical figures remain unmodified as historical observations.

## NumPy versus FAISS

- Evaluated configurations: 12.
- Retrieved-ID overlap: 100%.
- Maximum observed score difference: 0.00000018.
- NumPy median latency was lower for all evaluated configurations.

Do not extrapolate this small corpus benchmark to larger corpora or different hardware. The experiment scripts remain under `experiments/`; running them requires the ignored local artifacts and the optional benchmark dependency.
