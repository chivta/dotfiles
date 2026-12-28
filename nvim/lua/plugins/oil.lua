return {
  -- oil opens directories, so `nvim .` lands in it and not in the snacks tree.
  { "folke/snacks.nvim", opts = { explorer = { replace_netrw = false } } },
  {
    "stevearc/oil.nvim",
    lazy = false,
    init = function()
      -- :restart restores files while oil is still loading the start directory,
      -- and oil then sets its filetype on whichever file took over the window.
      vim.api.nvim_create_autocmd("FileType", {
        pattern = "oil",
        nested = true,
        callback = function(ev)
          if not vim.api.nvim_buf_get_name(ev.buf):find("^oil[%w-]*://") then
            vim.bo[ev.buf].filetype = vim.filetype.match({ buf = ev.buf }) or ""
          end
        end,
      })
    end,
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
