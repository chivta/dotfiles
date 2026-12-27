-- Changes to LazyVim's default options.
local SCROLL_OFF = 8
local INDENT_WIDTH = 4

-- Auto-save writes constantly, so formatting stays manual: <leader>cf.
vim.g.autoformat = false
vim.g.lazyvim_ts_lsp = "tsc"

local opt = vim.opt

opt.scrolloff = SCROLL_OFF
opt.inccommand = "split"
opt.listchars:remove("trail")

opt.shiftwidth = INDENT_WIDTH
opt.tabstop = INDENT_WIDTH
opt.softtabstop = INDENT_WIDTH

-- Over SSH the system clipboard is the local terminal's, reached via OSC 52.
opt.clipboard = "unnamedplus"
if vim.env.SSH_TTY then
  vim.g.clipboard = "osc52"
end
