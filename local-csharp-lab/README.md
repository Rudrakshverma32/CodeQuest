# Garage audit

Use Mono with mcs. No external libraries are needed.

```sh
mcs -langversion:7.2 Garage.cs
mono Garage.exe --test
mono Garage.exe
```

Each input line starts with three empty spaces. Enter +A to park car A and -A for its departure. Separate commands with commas, without spaces. Use one uppercase ASCII letter per car. Empty fields, unknown signs and malformed IDs are invalid. A repeated arrival, a full garage or an absent departure counts as a rejection. Only accepted commands change the set.

Try `+A,+B,+C,+D,-B,+D`. The report is `3 5 1 0` for occupied spaces, accepted commands, rejections and invalid rows. The first attempt to park D fails. After B leaves, D gets the newly free space.

For practice, copy Garage.cs and empty the body of Apply. Run the tests. Restore syntax validation first, then implement arrival and departure rules and update the counters. Add a test that tries to park the same car again after it has left. Explain why a batch of n commands takes linear time with a fixed capacity. The set holds at most three items. Split allocates an array proportional to the batch size.
