return {
  "folke/snacks.nvim",
  opts = {
    picker = {
      sources = {
        files = { hidden = true, ignored = true, exclude = { "node_modules" } },
        grep = { hidden = true },
        grep_word = { hidden = true },
        -- Like VSCode, the tree shows gitignored files too (.env) but not .git.
        explorer = {
          hidden = true,
          ignored = true,
          exclude = { ".git" },
          -- node_modules stays in the tree but is left out of its search.
          finder = function(opts, ctx)
            if not ctx.filter:is_empty() then
              opts = Snacks.picker.util.shallow_copy(opts)
              opts.exclude = { ".git", "node_modules" }
            end
            return require("snacks.picker.source.explorer").explorer(opts, ctx)
          end,
        },
      },
    },
  },
}
