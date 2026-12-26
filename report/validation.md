# Validation notes

Draft 0.9 checker on Python 3.12.10. Format and repeatability passed on both files. Score weights are 50% application recall at 2% false-positive rate, 25% ring precision and 25% ring recall. The checker sets a ranking threshold independently of the dashboard cutoff.

| Set | Score | Application recall | Ring precision | Ring recall |
| --- | ---: | ---: | ---: | ---: |
| Supplied 200-row sample | 91.7 | 100% | 100% | 66.7% |
| Seed 26, 5000 applications, 195 positives | 96.8 | 96.9% | 100% | 93.3% |

Both sets were inspected during development. Neither estimates performance on hidden data. The sample misses one of three rings at the review threshold. The generated file misses two of 30.

## Generalisation exercise
Training seeds 0–3 exclude relay rings. We inspected relay behaviour during rule development on seed 88. The final check uses fresh seed 1927. The relay topology was unseen by the fitted logistic model but informed the review rules. At the 0.5 review threshold, 188 of 188 positives were flagged and 0 of 4812 legitimate applications were flagged, including after randomising legitimate PIN codes. Removing all shared device and SIM links dropped detection to 0 of 188. These easy, disconnected components favour graph rules. The simulator does not model interacting rings or collisions with legitimate users. One shared hub can wrongly merge groups. Small device-only rings are intentionally downweighted and may be missed.

## Timing and assumptions
Target under one second per 5000-row batch on this laptop. Scoring alone took 37–47 ms for these scenarios, excluding startup and file reads. The checker also completed two consistent runs. No production latency claim.

The local PS-02 starter README defines fields and constraints. The official brief at https://buildforbillions.truebalance.net/ motivates typed links and the scenario types. Ring sizes, prevalence within the permitted range, PIN pool, times, channel mix, names and ticket distributions are simulation choices, not measured Indian base rates. PIN values do not represent verified city tiers. No UPI field is emitted because the starter CSV excludes it. Public calibration is outstanding.
