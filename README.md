# Wrist sensor ablation audit

Does the average hide the wearers who depend most on a sensor? This small Python tool scores paired predictions from three conditions on the same held-out windows. It gives each participant equal weight, even if one person recorded much longer sessions.

The question comes from [Hauptmann et al., μDPad](https://siplab.org/projects/microDPad), particularly the plot of gains by participant. [Xue et al., Multi-site PPG](https://arxiv.org/abs/2605.17859) motivates a related question about the importance of optical sensor placement. Their heart-rate benchmark has a different endpoint. Neither dataset is bundled or evaluated here.

## Run locally

Python 3.10+ with the standard library is sufficient.

```sh
python -m unittest -v
python compare.py
python compare.py predictions.csv
```

Without a file the program uses fixed **synthetic** predictions. The example deliberately makes the effect of masking larger for some simulated participants. The expected 2.36 percentage point mean loss checks the implementation only.

## Input contract

```csv
participant,window,seconds,truth,motion,fused,masked
a,1,1,rest,rest,rest,left
a,2,1,left,rest,left,left
b,1,1,rest,rest,rest,rest
b,2,1,right,right,right,rest
```

Use a participant-disjoint test split. Keep training, model selection and threshold tuning outside that split. Supply non-overlapping windows, one row per participant and window ID, with one decision per window. Use the literal label `rest` for background and consistent gesture labels. Supply motion-only predictions, fused predictions and predictions from the same fused model with one prespecified optical channel masked. Document the fill value and channel separately. Run once per masking condition and keep the same rows across runs. Keep human recordings and identifying information private.

## Interpretation

- Accuracy counts exact matches across all windows. Loss is fused accuracy minus masked accuracy in percentage points. The percentile interval resamples participants with replacement 2,000 times, keeping paired conditions together. Small samples give unstable intervals.
- A miss means predicting rest during a gesture. A wrong direction hurts accuracy but counts separately from a miss by definition. A false positive is an active prediction during rest. Adjacent false windows may belong to one event. To count actual commands, evaluate the deployed decoder with its timing rules.
- The assumptions about training splits, time overlap and channel masking must be checked upstream. Masking cannot establish what physical refitting does to a sensor. The program neither fits a model nor validates a wearable.

Independent software exercise developed with OpenAI Codex assistance. No affiliation with either research group.
