# ClauseGuard

AI-Powered Agreement Analysis Platform

## About

ClauseGuard is an AI-powered platform designed to
analyze legal agreements and identify important clauses.

## Project Status

Currently under development.

## Technologies

- Python
- JavaScript
- React
- Git
- GitHub

## CUAD Benchmark Results

The best evaluated run used `llama3.2:3b` on 102 test contracts across 14 clause categories.

| Metric | Category presence | Clause extraction |
| --- | ---: | ---: |
| Precision | 55.71% | 11.03% |
| Recall | 58.80% | 28.91% |
| F1 score | 57.21% | 15.97% |

Clause extraction used greedy one-to-one token F1 matching with a 0.5 threshold.

### Limitations

Clause extraction produced many false positives and missed 541 of 761
reference clauses. Liquidated Damages accounted for 1,203 of the 1,774
false positives. These results are from CUAD, not an evaluation of
Indian legal agreements. ClauseGuard is a review aid, not a substitute
for a lawyer.
