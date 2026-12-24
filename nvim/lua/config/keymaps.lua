-- Deletes and changes go to the black-hole register, so only yank touches the
-- clipboard.
local BLACK_HOLE_KEYS = { "d", "D", "c", "C", "x" }

for _, key in ipairs(BLACK_HOLE_KEYS) do
  vim.keymap.set({ "n", "x" }, key, '"_' .. key, { desc = "Delete without copying" })
end
vim.keymap.set("x", "p", "P", { desc = "Paste without copying the replaced text" })

-- kitty sends readline bytes for mac line-editing chords (kitty/macos.conf).
-- vim-rsi covers insert and command-line mode; these cover the rest.
vim.keymap.set({ "n", "x" }, "<C-a>", "^", { desc = "Start of line (Cmd+Left)" })
vim.keymap.set({ "n", "x" }, "<C-e>", "$", { desc = "End of line (Cmd+Right)" })

vim.keymap.set("n", "<C-p>", "<leader><space>", { remap = true, desc = "Find files" })
vim.keymap.set("n", "<leader>o", "Go", { desc = "Append line at EOF and insert" })
vim.keymap.set("v", "<Esc>[25;5~", '"+y', { silent = true, desc = "Copy selection" })
