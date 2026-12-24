-- telescope: file and text pickers. Keymaps: <C-p> and <leader>pf find files,
-- <leader>ps live grep, <leader>pw grep word under cursor or selection,
-- <leader>fh help, <leader>fk keymaps, <leader>fd diagnostics, <leader>fs
-- workspace symbols, <leader>fr resume last picker, <leader>fb buffers.
local builtin = require("telescope.builtin")

-- Frees <C-u> in the prompt so Cmd+Backspace (kitty sends <C-u>) clears it
-- instead of scrolling the preview.
require("telescope").setup({
  defaults = { mappings = { i = { ["<C-u>"] = false } } },
})

vim.keymap.set("n", "<leader>fh", builtin.help_tags, { desc = "Find help" })
vim.keymap.set("n", "<leader>fk", builtin.keymaps, { desc = "Find keymaps" })
vim.keymap.set("n", "<leader>fd", builtin.diagnostics, { desc = "Find diagnostics" })
vim.keymap.set("n", "<leader>fs", builtin.lsp_dynamic_workspace_symbols, { desc = "Find workspace symbols" })
vim.keymap.set("n", "<leader>fr", builtin.resume, { desc = "Resume last picker" })
vim.keymap.set("n", "<leader>fb", builtin.buffers, { desc = "Find buffers" })
vim.keymap.set("n", "<C-p>", builtin.find_files, { desc = "Find files" })
vim.keymap.set("n", "<leader>pf", builtin.find_files, { desc = "Find files" })
vim.keymap.set("n", "<leader>ps", builtin.live_grep, { desc = "Grep project" })
vim.keymap.set({ "n", "x" }, "<leader>pw", builtin.grep_string, { desc = "Grep word under cursor or selection" })
