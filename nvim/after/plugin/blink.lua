-- blink.cmp: completion popup fed by LSP, paths, snippets and buffer words.
-- Keys follow VSCode on top of the "enter" preset: <Tab> or <CR> accepts the
-- menu item, <Up>/<Down> select, <C-space> opens, <C-e> closes. With no menu
-- open, <Tab> jumps snippet placeholders, then accepts Copilot ghost text, then
-- inserts a tab. Vim keys stay too: <C-n>/<C-p> select, <C-y> accept, <C-b>/<C-f> scroll docs. <C-s>
-- toggles signature help; <C-k> is left to Cmd+Delete (remap.lua). LSP
-- capabilities are picked up automatically through vim.lsp.config on 0.11+.

-- Signature help shows one overload with a counter, and <Up>/<Down> switch it,
-- like VSCode. blink itself lists every overload at once.
local overloads = {}
local selected_overload = 1

local function show_one_overload(lsp_source, context, callback)
  return lsp_source:get_signature_help(context, function(help)
    if not help or #help.signatures == 0 then
      overloads = {}
      return callback(help)
    end

    local previous = context.is_retrigger and overloads[selected_overload]
    overloads = help.signatures
    selected_overload = (help.activeSignature or 0) + 1
    for i, signature in ipairs(overloads) do
      if previous and signature.label == previous.label then
        selected_overload = i
      end
    end

    local shown = vim.deepcopy(overloads[selected_overload])
    if #overloads > 1 then
      shown.label = ("%s  (%d/%d)"):format(shown.label, selected_overload, #overloads)
    end
    help.signatures = { shown }
    help.activeSignature = 0
    callback(help)
  end)
end

local function cycle_overload(step)
  return function(cmp)
    if not cmp.is_signature_visible() or #overloads < 2 then
      return
    end
    selected_overload = (selected_overload - 1 + step) % #overloads + 1
    vim.schedule(require("blink.cmp.signature.trigger").show)
    return true
  end
end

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
    ["<Up>"] = { "select_prev", cycle_overload(-1), "fallback" },
    ["<Down>"] = { "select_next", cycle_overload(1), "fallback" },
    ["<C-y>"] = { "select_and_accept", "fallback" },
    ["<C-k>"] = false,
    ["<C-s>"] = { "show_signature", "hide_signature", "fallback" },
  },
  completion = {
    menu = { draw = { columns = { { "kind_icon" }, { "label", "label_description", gap = 1 }, { "kind" } } } },
    documentation = { auto_show = true },
  },
  signature = { enabled = true },
  sources = {
    default = { "lsp", "path", "snippets", "buffer" },
    -- friendly-snippets' TypeScript set lacks the JS basics (cl, log, ...).
    providers = {
      lsp = { override = { get_signature_help = show_one_overload } },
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
