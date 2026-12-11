-- which-key: popup listing the keymaps that follow a pressed prefix. Every
-- keymap in this config carries a `desc`, which-key shows it. The groups below
-- label the prefixes of the keymap namespace.
local GROUPS = {
  { "<leader>p", group = "project" },
  { "<leader>f", group = "find (telescope)" },
  { "<leader>h", group = "git hunk" },
  { "<leader>u", group = "ui toggles" },
  { "gr", group = "lsp" },
}

require("which-key").setup({ spec = GROUPS })
