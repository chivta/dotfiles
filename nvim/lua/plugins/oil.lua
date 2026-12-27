return {
  -- oil opens directories, so `nvim .` lands in it and not in the snacks tree.
  { "folke/snacks.nvim", opts = { explorer = { replace_netrw = false } } },
  {
    "stevearc/oil.nvim",
    lazy = false,
    opts = {
      view_options = { show_hidden = true },
      -- Left to LazyVim's window navigation.
      keymaps = { ["<C-h>"] = false, ["<C-l>"] = false },
    },
    keys = {
      { "-", "<cmd>Oil<cr>", desc = "Open parent directory" },
      { "<leader>pv", "<cmd>Oil<cr>", desc = "Open parent directory" },
    },
  },
}
