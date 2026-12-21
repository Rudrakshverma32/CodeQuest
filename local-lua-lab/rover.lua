local Rover = {}
Rover.__index = Rover

function Rover.new()
  return setmetatable({position=2, energy=6, blocked=0, invalid=0}, Rover)
end

function Rover:step(command)
  if command == "C" then
    self.energy = math.min(6, self.energy + 2)
    return "charge"
  end
  if command ~= "L" and command ~= "R" then
    self.invalid = self.invalid + 1
    return "invalid"
  end
  local nextPosition = self.position + (command == "R" and 1 or -1)
  if self.energy == 0 or nextPosition < 0 or nextPosition > 4 then
    self.blocked = self.blocked + 1
    return "blocked"
  end
  self.position = nextPosition
  self.energy = self.energy - 1
  return "move"
end

function Rover:report()
  return table.concat({self.position, self.energy, self.blocked, self.invalid}, " ")
end

function Rover.simulate(route)
  local rover = Rover.new()
  for command in route:gmatch(".") do rover:step(command) end
  return rover:report()
end

return Rover
