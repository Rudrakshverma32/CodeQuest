# Transit card audit

Use Kotlin/JVM 1.9.24 and JDK 21. From this folder compile the single source file and run the self-tests.

```sh
kotlinc Transit.kt -jvm-target 17 -include-runtime -d transit.jar
java -jar transit.jar --test
java -jar transit.jar
```

Each line starts a new card. Type a batch and press Enter. Separate commands with commas and no spaces. Enter with I1 through I5 and leave with O1 through O5. A second entry or an exit while idle is rejected. Each malformed token, including an empty field, counts as invalid. Neither type of failure changes the active trip.

| Batch | Fare, trips, rejected, invalid, open zone |
|---|---|
| I2,I5,O4,X,I1 | 20 1 1 1 1 |
| I4,O4 | 10 1 0 0 0 |
| I1,,O5, | 30 1 0 2 0 |

An exit costs 10 plus five per zone of distance. A same-zone journey costs 10. An open trip has no fare until checkout. Zero in the last column means idle.

## Practice

In a copy of Transit.kt replace the body of audit with `return Report(0, 0, 0, 0, null)`. Compile and run the tests. Add validation first, then entry and exit rules. Finally calculate the fare and verify all eight batches and 25 zone pairs. Add a second card and check that interleaving trips never mixes their origins.

The reference visits each character a bounded number of times. The state has constant size. Splitting the input creates temporary storage proportional to the batch length.
