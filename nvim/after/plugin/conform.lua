-- conform: format by hand with <leader>=. Go runs goimports then gofumpt, web files use
-- prettier, Lua uses stylua. Filetypes without an entry fall back to the LSP.
local FORMAT_TIMEOUT_MS = 1000
local PRETTIER_FILETYPES = {
  "typescript",
  "typescriptreact",
  "javascript",
  "javascriptreact",
  "json",
  "css",
  "html",
  "yaml",
  "markdown",
}

local formatters_by_ft = {
  go = { "goimports", "gofumpt" },
  lua = { "stylua" },
}
for _, ft in ipairs(PRETTIER_FILETYPES) do
  formatters_by_ft[ft] = { "prettier" }
end

local INDENT_WIDTH = "4"

require("conform").setup({
  formatters_by_ft = formatters_by_ft,
  -- A project's own prettier/stylua config still wins over these defaults.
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
  default_format_opts = { timeout_ms = FORMAT_TIMEOUT_MS, lsp_format = "fallback" },
})

vim.keymap.set({ "n", "x" }, "<leader>=", require("conform").format, { desc = "Format file or selection" })
