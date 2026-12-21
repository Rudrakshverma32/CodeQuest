# THREADLY returns lab

Run `python audit.py` and `python test.py` from this folder with Python 3.10 or later. The lab uses the standard library. The synthetic CSV contains one candidate order per row. Row numbers in the log exclude the header.

An ID must be one uppercase ASCII letter. Amounts use one to three decimal digits in whole currency units. K means kept and R means fully returned. Check validity before resolving duplicates. The in-app grader uses the first valid row. The second report explores the effect of accepting the last valid update.

Read each report as accepted orders, returned orders, gross, refunds, net, duplicates and invalid rows. The first policy gives 6 3 278 128 150 2 2. Switching policies leaves the return count unchanged while reducing net by 10. Order A changes from kept to returned and order B changes from returned to kept. Without timestamps and an authoritative update rule, neither report establishes which event is correct.

Try adding a corrected X row and predict both reports. Explain how a zero-value return affects each percentage. Restore the original CSV before running the sample tests.
