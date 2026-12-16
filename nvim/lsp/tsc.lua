-- tsc overrides, merged over nvim-lspconfig's lsp/tsc.lua defaults. That is
-- TypeScript 7's native `tsc --lsp`, taken from the project's node_modules, so
-- the editor type-checks with the same compiler and tsconfig as the CLI.
-- Inlay hints start on and show variable and parameter types only;
-- <leader>uh still toggles them.
return {
  settings = {
    ["js/ts"] = {
      inlayHints = {
        parameterNames = { enabled = "none" },
        parameterTypes = { enabled = true },
        variableTypes = { enabled = true },
        propertyDeclarationTypes = { enabled = false },
        functionLikeReturnTypes = { enabled = false },
        enumMemberValues = { enabled = false },
      },
    },
  },
  on_attach = function(_, bufnr)
    vim.lsp.inlay_hint.enable(true, { bufnr = bufnr })
  end,
}
