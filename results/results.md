# Results

Model: claude-opus-5-5

| Pair | Strategy | Gold type | Predicted type | Type correct | Claim correct | Explanation (1-5) |
| --- | --- | --- | --- | --- | --- | --- |
| pair1 | zero_shot | methodological_disagreement | methodological_disagreement | yes | yes | 5 |
| pair1 | few_shot | methodological_disagreement | methodological_disagreement | yes | yes | 4 |
| pair1 | structured | methodological_disagreement | methodological_disagreement | yes | yes | 3 |
| pair2 | zero_shot | contradictory_results | replication_failure | no | yes | 3 |
| pair2 | few_shot | contradictory_results | methodological_disagreement | no | yes | 4 |
| pair2 | structured | contradictory_results | methodological_disagreement | no | yes | 3 |
| pair3 | zero_shot | effect_size_disagreement | methodological_disagreement | no | yes | 3 |
| pair3 | few_shot | effect_size_disagreement | methodological_disagreement | no | yes | 3 |
| pair3 | structured | effect_size_disagreement | methodological_disagreement | no | yes | 2 |

| Strategy | Type accuracy | Claim correct (partial = 0.5) | Mean explanation score |
| --- | --- | --- | --- |
| zero_shot | 1 / 3 | 3 / 3 | 3.7 |
| few_shot | 1 / 3 | 3 / 3 | 3.7 |
| structured | 1 / 3 | 3 / 3 | 2.7 |
