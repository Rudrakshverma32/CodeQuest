# Lua practice · Part 40

## Lua · Solar rover

### Start here

Open Local variables. Run the example, predict the second output, then replace print(x) in the coding lab. Use Lua 5.4 and keep the input line.

### Walk the track

Start on square 2 of 0 through 4 with 6 units of energy. Each R or L costs one unit and moves one square right or left. If energy is zero or the destination is outside the track, count a block and change nothing else.

### Charge and validate

C restores two units up to six, even from zero. Any other ASCII character apart from L and R is invalid. Commands are case sensitive. Enter a single token without spaces.

### Worked route

RRRCL? moves to 3 then 4. The third R is blocked, leaving 4 energy. C fills the battery and L moves to 3 with 5 energy. The question mark is invalid. Report position, energy, blocks and invalid commands as 3 5 1 1.

### Test the rules

Try LRLRLRR and then append CL. The seventh move fails at zero energy. Recharging enables the final left move. Verify that every step stays within both bounds. See local-lua-lab for an independent project.

## Lua · 24 challenges

### Basics

1. Swap two temperatures.  2. Split seconds into minutes and seconds.  3. Convert zero to a boolean explicitly.  4. Classify a signed altitude.

### Sequences

5. Rotate three coordinates.  6. Remove a middle waypoint.  7. Reverse a dense route.  8. Find the first repeated stop.

### Text

9. Validate R plus three digits.  10. Count code points in a name.  11. Compress repeated spaces.  12. Parse a signed coordinate pair.

### Functions

13. Return a range and its size.  14. Build two independent counters.  15. Apply a callback three times.  16. Cache route lengths.

### Objects

17. Create a fresh rover per call.  18. Add a reset method.  19. Use a default speed through __index.  20. Protect a failed charge check with pcall.

### Missions

21. Yield one command at a time.  22. Log the first blocked index.  23. Count visits to each square.  24. Compare two routes by final energy.

## Lua · Project assessments

### Checkpoint 1 · Scanner

Return the first invalid index or zero. Test L, R? and r.

### Checkpoint 2 · Motor

Reject moves beyond either edge. Prove LLLR ends on square 1 from square 2.

### Checkpoint 3 · Battery

Implement a charging method. Verify starting levels 0, 5 and 6 all stay within limits.

### Final 1 · Solar rover

Implement the four-field report. Compare the sample with the simulator and explain what happens when a move at an edge also has zero energy.

### Final 2 · Flight recorder

Extend the local module to record every position, including the initial square. Verify a route of n commands produces n+1 positions and replay a failed move.

### Self-assessment

Award four points for correct results, two for edge cases, two for explaining the bounds and two for readable functions.
