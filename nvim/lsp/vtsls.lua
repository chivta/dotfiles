-- vtsls overrides, merged over nvim-lspconfig's lsp/vtsls.lua defaults.
-- Inlay hints start on in TypeScript buffers; <leader>uh still toggles them.
return {
  settings = {
    typescript = {
      inlayHints = {
        parameterTypes = { enabled = true },
        variableTypes = { enabled = true },
      },
    },
  },
  on_attach = function(_, bufnr)
    vim.lsp.inlay_hint.enable(true, { bufnr = bufnr })
  end,
}
