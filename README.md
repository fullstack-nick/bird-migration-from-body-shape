# Predicting Bird Migration from Body Shape

A pointed wing is one clue that a bird species may migrate. Do its beak, legs, tail and wing length help identify migrants when every test species belongs to a genus the models have never seen? A genus is a group of closely related species.

**Yes, in this dataset.** On 1,809 species from 422 previously unseen genera, adding seven measurements raised average precision from **0.395 to 0.655** for a random forest. Logistic regression also improved, with a smaller gain.

[Read the analysis notebook](bird-migration.ipynb) · [Four-page report](docs/report.pdf) · [Presentation slides](docs/slides.pdf) · [AVONET dataset](https://doi.org/10.6084/m9.figshare.16586228.v7)

## What the models learned

Only 258 of the 1,809 test species were predominantly long-distance migrants. Average precision (AP) measures how well a model moves migrants toward the top of its list as more species are included. Giving every species the same score yields the test migrant fraction, **0.143**.

| Algorithm | Wing pointedness alone | All eight measurements | Paired AP gain (95% interval) |
| --- | ---: | ---: | ---: |
| Logistic regression | 0.279 | 0.340 | +0.061 (0.018 to 0.119) |
| Random forest | 0.395 | 0.655 | +0.260 (0.158 to 0.351) |

Each row compares the same algorithm on the same species. The intervals resample whole test genera 2,000 times and treat the trained models as fixed. [Full results](results/final-results.csv) · [Paired intervals](results/paired-test-gains.csv)

![Precision versus recall on the reserved genera. The eight-measurement random forest has higher precision across most of the recall range.](results/precision-recall.png)

Suppose there were time to review only the highest-ranked tenth. Of the 181 species selected by the eight-measurement forest, **125 were migrants**. That gives 69% precision and recovers 48% of all test migrants. The other 133 migrants fell below the cutoff.

## How the comparison worked

1. **Define the population.** AVONET combines measurements from live birds and museum specimens. Each row represents a species average. Starting with 11,009 BirdLife species, the analysis retained 9,004 with measured traits and one of two labels. Of these, 8,057 were year-round residents and 947 were predominantly long-distance migrants. Species with intermediate or missing migration labels were excluded.
2. **Choose a meaningful baseline.** The hand-wing index measures how far the outer flight feathers project relative to wing length. The full model keeps that index and adds wing, tail and lower-leg lengths, two beak lengths, beak width and beak depth. Taxonomy and geography never enter the models as predictors.
3. **Keep close relatives together.** Splitting by genus kept every test genus out of training. All four models used the same five genus-grouped validation folds on the 7,195 development species. The logistic regression pipeline learned the scale of each measurement inside each training fold.
4. **Select settings before scoring the test set.** Mean development AP determined regularization for logistic regression and tree depth and minimum leaf size for the 150-tree forests. All four fitted models then ranked the same reserved species. [Development folds](results/development-folds.csv) · [Selected settings](results/selected-models.json) · [Species-level test scores](results/test-predictions.csv)

## What the result can tell us

The seven extra measurements helped **as a group**. This experiment cannot assign the gain to beak length or tail length individually. It classifies species in two catalog categories. Species averages hide individual variation, related species may share behavior, and the sources do not identify which migration labels, if any, were inferred from relatives. A useful follow-up would test the beak and tail measurements separately and validate the ranking against independent movement observations.

## Reproduce the analysis

To check the five published AP scores and genus separation from the saved test predictions, run the following from the repository root. This check uses only the Python standard library.

```sh
python scripts/verify_results.py
```

For the full analysis, use Python 3.12. The recorded run used 3.12.14. In an activated virtual environment, run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name bird-migration --display-name "Bird migration"
jupyter execute --kernel_name=bird-migration --timeout=600 --inplace bird-migration.ipynb
```

The first run downloads the [17.8 MB AVONET v7 archive](https://ndownloader.figshare.com/files/38429873) into `data/` and checks its SHA-256. For offline use, save that file as `data/avonet.zip` first. The notebook verifies the [original species split](data/species-split.csv) and regenerates the figures, result tables and fitted forest under `results/`. The report and slides are snapshots of the completed analysis.

Nick Petrushin developed this project for *Introduction to Machine Learning and Data Mining* at Central European University. Codex assisted with implementation, execution checks and preparation of the write-up and slides. See [data and artwork credits](docs/credits.md) for sources and reuse terms.
