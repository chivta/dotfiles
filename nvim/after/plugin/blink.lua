-- blink.cmp: completion popup fed by LSP, paths, snippets and buffer words.
-- Keys follow VSCode on top of the "enter" preset: <Tab> or <CR> accepts the
-- menu item, <Up>/<Down> select, <C-space> opens, <C-e> closes. With no menu
-- open, <Tab> jumps snippet placeholders, then accepts Copilot ghost text, then
-- inserts a tab. Vim keys stay too: <C-n>/<C-p> select, <C-y> accept, <C-b>/<C-f> scroll docs. <C-s>
-- toggles signature help, which never opens by itself; <C-k> is left to Cmd+Delete (remap.lua). LSP
-- capabilities are picked up automatically through vim.lsp.config on 0.11+.
require("blink.cmp").setup({
  keymap = {
    preset = "enter",
    ["<Tab>"] = {
      function(cmp)
        if cmp.snippet_active() then
          return cmp.accept()
        end
        return cmp.select_and_accept()
      end,
      "snippet_forward",
      function()
        return vim.lsp.inline_completion.get()
      end,
      "fallback",
    },
    ["<C-y>"] = { "select_and_accept", "fallback" },
    ["<C-k>"] = false,
    ["<C-s>"] = { "show_signature", "hide_signature", "fallback" },
  },
  completion = {
    menu = { draw = { columns = { { "kind_icon" }, { "label", "label_description", gap = 1 }, { "kind" } } } },
    documentation = { auto_show = true },
  },
  signature = { enabled = true, trigger = { enabled = false } },
  sources = {
    default = { "lsp", "path", "snippets", "buffer" },
    -- friendly-snippets' TypeScript set lacks the JS basics (cl, log, ...).
    providers = {
      snippets = {
        opts = {
          extended_filetypes = {
            typescript = { "javascript" },
            typescriptreact = { "javascript" },
          },
        },
      },
    },
  },
  fuzzy = { implementation = "prefer_rust_with_warning" },
})
