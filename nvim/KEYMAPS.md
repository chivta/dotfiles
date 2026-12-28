# Keymaps

This config is LazyVim. Its own keys are at https://www.lazyvim.org/keymaps and under `<Space>`, where which-key lists what follows. This file covers only what differs from LazyVim. Update it in the same commit as any keymap change.

The config from before LazyVim is in `../nvim-archive`, with its own `KEYMAPS.md`.

| Keys | Mode | Action | Defined in |
|---|---|---|---|
| `d`, `D`, `c`, `C`, `x` | n, x | delete without touching the clipboard | `lua/config/keymaps.lua` |
| `p` | x | paste over the selection, clipboard keeps the pasted text | `lua/config/keymaps.lua` |
| `<Del>`, `X` | x | cut selection, cut whole lines (stock Vim) | |
| `<C-a>`, `<C-e>` | n, x | start, end of line (Cmd+Left, Cmd+Right) | `lua/config/keymaps.lua` |
| `<leader><space>` | n | find files in the project, most recently opened first (the current file is not moved up) | `lua/plugins/picker.lua` |
| `<C-p>` | n | find files, same as `<leader><space>` | `lua/config/keymaps.lua` |
| `-`, `<leader>pv` | n | open parent directory (oil), edit the listing then `:w` to apply | `lua/plugins/oil.lua` |
| `<leader>o` | n | append line at end of file and insert | `lua/config/keymaps.lua` |
| `<Esc>[25;5~` | v | copy selection, sent by a terminal key chord | `lua/config/keymaps.lua` |
| `<Tab>` | i | accept the item picked in the completion menu; with no menu, next snippet field, then Copilot suggestion, then indent | `lua/plugins/completion.lua` |
| readline keys (`<C-a>`, `<C-e>`, `<M-b>`, `<M-f>`, ...) | i, cmd | Mac line editing from kitty (vim-rsi) | `lua/plugins/editor.lua` |

## Behavior

| What | LazyVim | This config | Defined in |
|---|---|---|---|
| Hidden files | hidden | shown in file search, grep and the explorer; file search and the explorer also show gitignored files, but neither searches `node_modules` | `lua/plugins/picker.lua` |
| `nvim <dir>` | explorer tree | oil | `lua/plugins/oil.lua` |
| Format on save | on | off, format with `<leader>cf` | `lua/config/options.lua` |
| Saving | `:w`, `<C-s>` | also a second after the last edit and on `<Esc>` from insert | `lua/config/autocmds.lua` |
| `:Q!` | none | revert the file to how it was when opened, write it, quit (`:Q` just quits) | `lua/config/autocmds.lua` |
| `<Esc>` leaving insert | cursor steps back | cursor stays on the character it was in front of | `lua/config/autocmds.lua` |
| `cl` + `<Tab>` in TypeScript | `close()` | `console.log();`, as in JavaScript | `snippets/typescript.json` |
| Indent | 2 | 4, Go and make use tabs | `lua/config/options.lua`, `lua/config/autocmds.lua` |
| Clipboard over SSH | off | local terminal's clipboard via OSC 52 | `lua/config/options.lua` |
