-- Editor options. Loaded from config/init.lua before any plugin.
local SCROLL_OFF = 8
local INDENT_WIDTH = 4
-- Milliseconds of idle before CursorHold fires and swap is written.
local UPDATE_TIME_MS = 250

local opt = vim.opt

opt.number = true
opt.relativenumber = true
opt.signcolumn = "yes"
opt.cursorline = true
opt.termguicolors = true
opt.scrolloff = SCROLL_OFF

opt.undofile = true
opt.updatetime = UPDATE_TIME_MS
opt.confirm = true

-- Yank and put use the system clipboard. Deletes skip it (see remap.lua).
-- Over SSH that is the local terminal's clipboard via OSC 52, forced because
-- unnamedplus turns off nvim's own OSC 52 detection.
opt.clipboard = "unnamedplus"
if vim.env.SSH_TTY then
  vim.g.clipboard = "osc52"
end

opt.ignorecase = true
opt.smartcase = true
opt.inccommand = "split"

opt.splitright = true
opt.splitbelow = true

opt.expandtab = true
opt.shiftwidth = INDENT_WIDTH
opt.tabstop = INDENT_WIDTH
opt.softtabstop = INDENT_WIDTH

-- Bundled ftplugins (lua, yaml, sh, ...) reset indent to 2; force it back.
-- Go and make keep their ftplugin's tabs, which their tooling requires.
local TAB_INDENTED_FILETYPES = { go = true, make = true }
vim.api.nvim_create_autocmd("FileType", {
  callback = function(args)
    if TAB_INDENTED_FILETYPES[args.match] then
      return
    end
    vim.schedule(function()
      if not vim.api.nvim_buf_is_valid(args.buf) then
        return
      end
      local bo = vim.bo[args.buf]
      bo.expandtab = true
      bo.shiftwidth = INDENT_WIDTH
      bo.tabstop = INDENT_WIDTH
      bo.softtabstop = INDENT_WIDTH
    end)
  end,
})

vim.diagnostic.config({
  severity_sort = true,
  virtual_text = true,
  float = { border = "rounded", source = true },
})
