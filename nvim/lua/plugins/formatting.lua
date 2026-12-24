local INDENT_WIDTH = "4"

return {
  "stevearc/conform.nvim",
  -- A project's own prettier/stylua config still wins over these defaults.
  opts = {
    formatters = {
      prettier = { prepend_args = { "--tab-width", INDENT_WIDTH, "--config-precedence", "prefer-file" } },
      stylua = {
        prepend_args = function(_, ctx)
          if vim.fs.root(ctx.dirname, { "stylua.toml", ".stylua.toml" }) then
            return {}
          end
          return { "--indent-type", "Spaces", "--indent-width", INDENT_WIDTH }
        end,
      },
    },
  },
}
