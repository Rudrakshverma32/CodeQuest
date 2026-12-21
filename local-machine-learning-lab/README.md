# THREADLY returns review

Run `python test.py` with Python 3.11 or newer to check the decision rule without external packages. For the training example install the dependencies in a virtual environment with `python -m pip install -r requirements.txt`, then run `python train.py`.

The synthetic orders.csv contains 240 independent fictional orders. Each record includes basket size, discount percentage, a binary indicator for a new size and a binary return outcome. The ID and split fields never enter the model. The CSV has 144 training, 48 validation and 48 test rows.

The script fits a scaler and logistic regression on training rows only. It rounds positive probabilities to integer percentages, compares two review cutoffs on validation data, then applies the selected rule once to the test set. Each false alarm costs one unit and each missed return costs three. Ties favor 70.

## Reading the sample run

Validation costs were 24 at 40 and 37 at 70. The report `40 24 19 10 15 4 22` means cutoff 40, validation cost 24, 19 true positives, 10 false positives, 15 true negatives, four false negatives and test cost 22. Never flagging a return costs 69 on these test rows. These figures illustrate the synthetic example only.

## Practice

Change the missed-return cost to one in a copy, update the baseline calculation, and predict the effect on validation results. To estimate performance after repeated tuning, use fresh unseen data. In a real deployment check that all features exist at decision time and follow returning customers across splits.
