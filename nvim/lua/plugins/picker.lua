return {
  "folke/snacks.nvim",
  opts = {
    picker = {
      sources = {
        files = { hidden = true, ignored = true, exclude = { "node_modules" } },
        grep = { hidden = true },
        grep_word = { hidden = true },
        -- Like VSCode, the tree shows gitignored files too (.env) but not .git.
        explorer = { hidden = true, ignored = true, exclude = { ".git" } },
      },
    },
  },
}
