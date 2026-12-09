-- nvim-autopairs: typing a quote inserts the closing one; typing it again steps
-- over it. Brackets are left unpaired.
local npairs = require("nvim-autopairs")
local UNPAIRED_BRACKETS = { "(", "[", "{" }

npairs.setup()
for _, bracket in ipairs(UNPAIRED_BRACKETS) do
  npairs.remove_rule(bracket)
end
