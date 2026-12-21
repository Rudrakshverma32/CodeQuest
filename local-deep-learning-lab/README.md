# Classify noisy bars with NumPy

Use Python 3.11 or newer in a virtual environment. Run `python -m pip install -r requirements.txt`, then `python test.py` and `python train.py`. This CPU lab needs no downloaded image dataset.

## Task

A generated 5 × 5 image contains a horizontal bar (0) or a vertical bar (1) plus Gaussian noise. Flatten each image into 25 inputs. The network has one hidden ReLU layer and one binary output logit. The eight-unit version has 25 × 8 + 8 + 8 + 1 = 217 parameters.

The program creates 400 training examples, 100 validation examples and 200 test examples with separate random seeds. Each split is balanced. Both candidate widths train for 300 updates using full-batch gradient descent. Each model keeps its lowest validation-loss checkpoint. Validation loss selects between widths 4 and 8 before the test set is evaluated.

## What to inspect

1. Follow the tensors in train.py. The first product transforms an N × 25 matrix into N × 8 for the wider model. The output is N × 1.
2. Check the loss. The expression logaddexp(0, logit) minus target times logit avoids taking a logarithm of a rounded probability.
3. Run test.py. It perturbs every parameter in both directions to check the backpropagation result. The test avoids ReLU kinks.
4. Compare validation loss with accuracy. The two numbers measure different properties of the predictions.

In the supplied run, width 8 won on validation loss and achieved 99% test accuracy. A constant guess gives 50% on the balanced split. These are synthetic images with the same noise process in every split. They tell us little about real photographs.

## Extension

Train on one noise level and evaluate on a fresh seed at a higher noise level. Record the validation rule and model choice before using the new test set. Compare mistakes by orientation.
