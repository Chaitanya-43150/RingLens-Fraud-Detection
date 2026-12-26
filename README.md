# RingLens | One Person, Many Phones

PS-02 · Build for Billions · Offline synthetic fraud review

Open RingLens.html in a browser and search for A04513. The group view shows why G1058 crosses the review threshold at its third application. Full-file scores use all evidence while the arrival column uses only information available at each timestamp. Search by application ID or group ID within flagged groups. The screen embeds synthetic data only.

## Run from the project root

Python 3.11 is the target. Local tests used 3.12.10. Scoring, training and tests use the standard library only. No downloads, external services or GPU are needed.

    python run.py --input testcases/applications.csv --output scores.csv

Only the input CSV is opened for reading by the scoring logic. The model coefficients are embedded in run.py. Each connected component receives one score. Groups scoring at least 0.50 get a ring ID. Review scores are not calibrated probabilities. No decision to decline should be automated from this output.

## Reproduce and test

    python generate.py
    python train.py
    python -m unittest
    python benchmark.py
    python evaluate.py
    python stress.py
    python replay.py testcases/applications.csv arrivals.csv
    python view.py

Generation recreates both labelled test files. Training recreates models/weights.json from separate seeds. It verifies the frozen coefficients without changing run.py. For a new model, explicitly review and replace WEIGHTS before validation. The benchmark compares a simple any-link rule, the frozen model and chronological replay. evaluate.py removes links and perturbs locations. The replay function in run.py processes events chronologically. The replay.py wrapper logs per-arrival latency, which varies between runs. The checker calls only run.py.

Optional notebook 01_data_review.ipynb needs a Jupyter kernel. Its command-line equivalent is python review_data.py.

## Validate with the starter kit from Windows CMD

    python "%USERPROFILE%\Downloads\starter-kit\starter-kit\bfb_checker.py" --problem PS-02 --repo . --run
    python "%USERPROFILE%\Downloads\starter-kit\starter-kit\bfb_checker.py" --problem PS-02 --repo . --run --sample

See report/memo.pdf for scoring rules, performance, timing and limitations. See report/sources.md for data assumptions and report/validation.md for evaluation details. Local draft scores are not hidden evaluation results. The three-minute captioned video is distributed separately. The project uses synthetic records only. AI assistance is disclosed in report/summary.md.
