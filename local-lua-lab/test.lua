local Rover = require("rover")
local cases = {
  {"RRRCL?", "3 5 1 1"}, {"LRLRLRR","2 0 1 0"}, {"LLL","0 4 1 0"},
  {"CC","2 6 0 0"}, {"xyz","2 6 0 3"}, {"LRLRLRRCL","1 1 1 0"},
  {"R","3 5 0 0"}, {"?C?","2 6 0 2"}, {"RRLLRRR","4 0 1 0"}
}
for _,case in ipairs(cases) do assert(Rover.simulate(case[1])==case[2],case[1]) end
print("PASS",#cases,"exact reports")
local count = 0
local function check(s)
  if #s < 8 then
    for _,k in ipairs({"L","R","C","?"}) do check(s..k) end
    return
  end
  local r = Rover.new()
  for k in s:gmatch(".") do
    local p,e,b,i = r.position,r.energy,r.blocked,r.invalid
    local result = r:step(k)
    assert(r.position>=0 and r.position<=4 and r.energy>=0 and r.energy<=6,s)
    if k=="?" then i=i+1
    elseif k=="C" then e=math.min(e+2,6)
    elseif e==0 or (p==0 and k=="L") or (p==4 and k=="R") then b=b+1
    else e=e-1 p=p+(k=="L" and -1 or 1) end
    assert(p==r.position and e==r.energy and b==r.blocked and i==r.invalid,s)
  end
  count=count+1
end
check("")
assert(count==65536)
print("PASS",count,"eight-command routes")
