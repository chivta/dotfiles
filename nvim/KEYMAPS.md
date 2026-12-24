# Keymaps

Every custom keymap and behavior change in this config. Update this file in the same commit as any keymap change. It is the source for the interactive guide.

Leader is `<Space>`. Press it and wait, and which-key lists what follows.

## Changes to stock Vim behavior

These keys do something different from what `:Tutor` or any Vim tutorial describes.

| Keys | Mode | Stock Vim | This config | Defined in |
|---|---|---|---|---|
| `y`, `p` | n, x | use the unnamed register | use the system clipboard (`clipboard=unnamedplus`, OSC 52 over SSH) | `lua/config/options.lua` |
| `d`, `D`, `c`, `C`, `x`, `s` | n, x | delete and save the text to the register | delete into the black-hole register, clipboard untouched | `lua/config/remap.lua` |
| `<leader>x{motion}` | n, x | none | cut: delete and copy to clipboard (`<leader>xiw`, visual `<leader>x`) | `lua/config/remap.lua` |
| `<leader>xx` | n | none | cut line | `lua/config/remap.lua` |
| `<leader>X` | n | none | cut to end of line | `lua/config/remap.lua` |
| `{count}j`, `{count}k` | n, x | move, not recorded as a jump | counts above 1 are added to the jumplist, so `<C-o>` returns to the start | `lua/config/remap.lua` |
| `<C-p>` | n | line up | find files (telescope) | `after/plugin/telescope.lua` |
| `<C-a>`, `<C-e>` | n, x | increment number, scroll down a line | start, end of line (Cmd+Left, Cmd+Right) | `lua/config/remap.lua` |
| `<Esc>` leaving insert | i | cursor steps one character back | cursor stays on the character it was in front of | `lua/config/remap.lua` |
| `-` | n | line up, first non-blank | open parent directory (oil) | `after/plugin/oil.lua` |
| any edit, `<Esc>` leaving insert | n, i | file stays unsaved until `:w` | file is written a second after the last edit, or at once on `<Esc>` (auto-save) | `lua/config/options.lua` |
| `"`, `'`, `` ` ``, `(`, `[`, `{` | i | inserts one character | inserts the closing quote or bracket too; typing it again steps over it | `after/plugin/autopairs.lua` |
| `:Q!` | cmd | none | revert the file to how it was when opened, write it, quit (`:Q` just quits) | `lua/config/options.lua` |

Consequences of the delete change: `ddp` no longer swaps lines and `xp` no longer swaps characters. Move text with `<leader>xx` then `p`. In visual mode `p` replaces the selection and copies the replaced text, while `P` keeps the clipboard.

## Project and files

| Keys | Mode | Action | Defined in |
|---|---|---|---|
| `<C-p>`, `<leader>pf` | n | find files (telescope) | `after/plugin/telescope.lua` |
| `<leader>ps` | n | grep project (telescope) | `after/plugin/telescope.lua` |
| `<leader>pw` | n, x | grep word under cursor or selection (telescope) | `after/plugin/telescope.lua` |
| `<leader>pv`, `-` | n | file explorer (oil), edit the listing then `:w` to apply | `lua/config/remap.lua`, `after/plugin/oil.lua` |
| `<leader>=` | n, x | format file or selection (prettier, goimports + gofumpt, stylua, else the LSP) | `after/plugin/conform.lua` |
| `<leader>o` | n | append line at end of file and insert | `init.lua` |

## Mac line editing

kitty turns these chords into readline keys (`kitty/macos.conf`, `kitty/kitty.conf`). vim-rsi maps them in insert and command-line mode, including the telescope prompt.

| Chord | Sends | Insert, command line | Normal, visual |
|---|---|---|---|
| Cmd+Left, Cmd+Right | `<C-a>`, `<C-e>` | start, end of line (vim-rsi) | start, end of line (`lua/config/remap.lua`) |
| Option+Left, Option+Right | `<M-b>`, `<M-f>` | word back, forward (vim-rsi) | `b`, `w` |
| Option+Backspace | `<M-BS>` | delete word before cursor (vim-rsi) | none |
| Cmd+Backspace | `<C-u>` | delete to start of line (stock Vim) | half page up |
| Cmd+Delete | `<C-k>` | delete to end of line (`lua/config/remap.lua`) | none |

vim-rsi also maps `<C-b>`, `<C-f>` (char left, right) and `<C-d>`, `<M-d>` (delete char, word forward) in insert mode. The original insert-mode `<C-a>` is on `<C-x><C-a>`.

## Telescope

| Keys | Action |
|---|---|
| `<leader>fh` | help tags |
| `<leader>fk` | keymaps |
| `<leader>fd` | diagnostics |
| `<leader>fs` | workspace symbols |
| `<leader>fb` | buffers |
| `<leader>fr` | resume last picker |

All in `after/plugin/telescope.lua`.

## LSP

Neovim 0.12 defaults, not remapped. Active in any buffer with a language server (gopls, tsc, lua_ls).

| Keys | Mode | Action |
|---|---|---|
| `K` | n | hover docs |
| `grn` | n | rename |
| `gra` | n, x | code action |
| `grr` | n | references |
| `gri` | n | implementation |
| `grt` | n | type definition |
| `grx` | n | run code lens (Go: run test, go mod tidy, go generate) |
| `gO` | n | document symbols |
| `<C-]>` | n | go to definition, `<C-o>` jumps back |
| `<C-s>` | i | toggle signature help (blink, `after/plugin/blink.lua`) |
| `]d`, `[d` | n | next, previous diagnostic |
| `<leader>uh` | n | toggle inlay hints, on by default in TypeScript (custom, `after/plugin/lsp.lua`, `lsp/tsc.lua`) |

## Completion

Keys follow VSCode. `<Tab>` tries each action in order: accept the menu item, jump to the next snippet placeholder, accept the Copilot ghost text, insert a tab.

| Keys | Mode | Action | Defined in |
|---|---|---|---|
| `<Tab>` | i | accept menu item, else next snippet placeholder, else Copilot suggestion, else tab | `after/plugin/blink.lua` |
| `<C-l>` | i | accept Copilot suggestion, even with the menu open | `after/plugin/lsp.lua` |
| `<CR>` | i | accept menu item, else newline | blink enter preset |
| `<Up>`, `<Down>` | i | previous, next item; with only signature help open, previous, next overload | `after/plugin/blink.lua` |
| `<C-n>`, `<C-p>` | i | next, previous item | blink enter preset |
| `<C-y>` | i | accept item | `after/plugin/blink.lua` |
| `<C-space>` | i | open completion menu | blink enter preset |
| `<C-e>` | i | close menu | blink enter preset |
| `<C-b>`, `<C-f>` | i | scroll docs popup | blink enter preset |
| `<S-Tab>` | i | previous snippet placeholder | blink enter preset |

## Git

| Keys | Action | Defined in |
|---|---|---|
| `]c`, `[c` | next, previous hunk | `after/plugin/gitsigns.lua` |
| `<leader>hp` | preview hunk | `after/plugin/gitsigns.lua` |
| `<leader>hr` | reset hunk | `after/plugin/gitsigns.lua` |
| `<leader>hb` | blame line | `after/plugin/gitsigns.lua` |
| `<leader>hd` | diff against index | `after/plugin/gitsigns.lua` |

## UI toggles

| Keys | Action | Defined in |
|---|---|---|
| `<leader>uh` | inlay hints | `after/plugin/lsp.lua` |

## Terminal escape sequences

| Sequence | Mode | Action | Defined in |
|---|---|---|---|
| `<Esc>[25;5~` | v | yank selection to clipboard, sent by a terminal key chord | `init.lua` |
