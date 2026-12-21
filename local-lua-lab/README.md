# Solar rover · Lua 5.4

Open this directory in a terminal. Run `lua5.4 main.lua "RRRCL?"` to get `3 5 1 1`. Run `lua5.4 test.lua` to verify the module. Use the name of your Lua 5.4 executable if different.

Start at 2 with 6 energy. L and R move one square and spend one energy. A move beyond 0–4 or without energy counts as one block and changes nothing else. C adds two energy up to six. Other printable ASCII characters count as invalid. Use a single token without spaces.

The report lists position, energy, blocked moves and invalid commands. Try adding a history table in Rover.new and recording the position after each step. Keep the report unchanged so the tests still work.
