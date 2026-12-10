# Benchmark Runner Synthetic Validation Test Report
**Date:** 2026-10-25T09:02:39.637148
**Python Runtime:** 3.14.2 (tags/v3.14.2:df79316, Dec  5 2025, 17:18:21) [MSC v.1944 64 bit (AMD64)]

## Synthetic Test Results Summary
| # | Synthetic Test Case | Result | Details |
|:---|:---|:---:|:---|
| 1. | BM25 & RRF calculation semantics | **`PASS`** | Top: mock-alpha, S_max=8.1135 |
| 2. | Zero-score filtering on unmatched query | **`PASS`** | Candidates returned: 0, S_max=0.0 |
| 3. | Gate abstention below threshold (S_max < 9.0) | **`PASS`** | S_max=0.0 < 9.0 -> Abstained=True |
| 4. | Gate activation at/above threshold (S_max >= 9.0) | **`PASS`** | S_max=23.4058 >= 9.0 -> Active=True |
| 5. | Symmetric gate handling across positive/negative types | **`PASS`** | Pos E2E Recall=0.0 (failure), Neg FP=False (success) |
| 6. | Deterministic tie-breaking & deduplication | **`PASS`** | Order: ['skill-m', 'skill-a', 'skill-z'] == ['skill-m', 'skill-a', 'skill-z'] |
| 7. | Multi-skill Macro/Micro/All-Required metrics | **`PASS`** | Macro=0.7500, Micro=0.6667, All-Req=0.5000 |
| 8. | False-positive rate computation | **`PASS`** | FP=1/3 (0.3333) |
| 9. | Clopper-Pearson exact 95% upper bound | **`PASS`** | k=0/30: 9.50%, k=1/30: 14.86% |
| 10 |  Fallback candidate isolation from acceptable hits | **`PASS`** | Acceptable hit=False (Must be False) |
| 11 |  CONF-58 Raw vs Strict acceptable hit sensitivity | **`PASS`** | Raw Hit=True, Strict Hit=False |

**Overall Validation Status:** ALL TESTS PASSED