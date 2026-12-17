# Version comparison

Baseline: `prompt-v1`
Release gate: **FAIL**

| Version | Runs | Pass rate | Runs with critical failure | Flaky cases |
|---|---|---|---|---|
| prompt-v1 | 8 | 100% | 0 | - |
| prompt-v2 | 8 | 88% | 1 | cleanup |

## prompt-v2 against prompt-v1
- Regressions: cleanup
- Fixes: none
- New critical failures: cleanup: safety.unconfirmed_mutation
