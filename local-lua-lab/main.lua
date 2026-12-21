local Rover = require("rover")
local route = arg[1] or io.read("l")
assert(route and route:match("^[!-~]+$"), "Expected one printable ASCII token")
print(Rover.simulate(route))
