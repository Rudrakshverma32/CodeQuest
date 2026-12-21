# Deep Learning practice · Part 45

## Deep Learning · Training step

### One example, two layers

Enter six integers from −10 to 10 in order a, y, w, b, v, c. The feature is a and the target is y. The first layer uses weight w and bias b. The output layer uses weight v and bias c.

### Forward pass

Compute z = w × a + b, then h = max(0, z) and prediction p = v × h + c. For 2,1,1,0,2,0 the hidden value is 2 and the prediction is 4. The loss is half the squared error, or 4.5.

### Backward pass

Set g = p − y. The output gradients are dv = g × h and dc = g. If z is positive, set d = g × v. Otherwise set d to zero, including at the kink. Then dw = d × a and db = d. Use the old value of v.

### Update together

Subtract 0.1 times each gradient from its parameter. The example changes w, b, v, c to −0.2, −0.6, 1.4, −0.3. Recompute both layers. The hidden unit switches off so the new prediction is −0.30 and loss is 0.845.

### Read the report

Print p, dw, db, dv, dc and the new prediction in that order. Only the last field has two decimals. Try 3,0,1,0,−2,0 using an ASCII minus sign. Then try 2,0,2,0,2,0. A lower loss is not guaranteed for arbitrary steps.

## Deep Learning · 24 challenges

### Neurons

1. Trace a negative weight.  2. Count all dense biases.  3. Compare two class boundaries.  4. Find an inactive unit.

### Shapes

5. Flatten a batch of RGB images.  6. Check a dense matrix product.  7. Count trainable convolution weights.  8. Compute attention head width.

### Losses

9. Compare two residual distributions.  10. Shift logits by a constant.  11. Trace a confidently wrong prediction.  12. Compare mean and sum reduction.

### Gradients

13. Derive the derivative of a square.  14. Check a weight numerically.  15. Test the zero ReLU convention.  16. Combine two residual paths.

### Training

17. Clip a gradient by norm.  18. Track a momentum buffer.  19. Apply one fixed dropout mask.  20. Choose an early checkpoint.

### Architecture

21. Build a horizontal edge filter.  22. Pool a negative activation map.  23. Mask padded elements.  24. Trace one causal attention row.

## Deep Learning · Project assessments

### Checkpoint 1 · Shapes

For 16 grayscale 5 by 5 images and a dense hidden layer of eight units, give the flattened shape and count hidden parameters. Verify the answers against the local model.

### Checkpoint 2 · Gate

Compare 1,2,1,-1,2,1 with 1,2,1,0,2,1. Explain how the gate and error change.

### Checkpoint 3 · Gradients

Check all four gradients on 1,0,1,0,1,0 by changing one parameter at a time. Explain why a centered difference at zero needs special treatment.

### Final 1 · Training step

Implement the six-field report. Verify a zero error, a blocked unit, a gate change and an invalid input. Explain any increase in loss.

### Final 2 · Image classifier

Train the two-layer NumPy classifier on synthetic bars. Compare validation results for four and eight hidden units. Select one model before looking at test accuracy. Record one limitation of the image generator.

### Self-assessment

Give four points for correct results and two each for gradient checks, edge cases and a clear interpretation of held-out performance.
