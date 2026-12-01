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
| `p`, `P` | n | `p` puts after the cursor or below the line, `P` before or above | swapped: `p` puts before or above, `P` after or below | `lua/config/remap.lua` |
| `{count}j`, `{count}k` | n, x | move, not recorded as a jump | counts above 1 are added to the jumplist, so `<C-o>` returns to the start | `lua/config/remap.lua` |
| `<C-p>` | n | line up | find files (telescope) | `after/plugin/telescope.lua` |
| `-` | n | line up, first non-blank | open parent directory (oil) | `after/plugin/oil.lua` |

Consequences of the delete change: `ddp` no longer swaps lines and `xp` no longer swaps characters. Move text with `<leader>xx` then `p`. In visual mode `p` replaces the selection and copies the replaced text, while `P` keeps the clipboard.

## Project and files

| Keys | Mode | Action | Defined in |
|---|---|---|---|
| `<C-p>`, `<leader>pf` | n | find files (telescope) | `after/plugin/telescope.lua` |
| `<leader>ps` | n | grep project (telescope) | `after/plugin/telescope.lua` |
| `<leader>pw` | n, x | grep word under cursor or selection (telescope) | `after/plugin/telescope.lua` |
| `<leader>pv`, `-` | n | file explorer (oil), edit the listing then `:w` to apply | `lua/config/remap.lua`, `after/plugin/oil.lua` |
| `<leader>o` | n | append line at end of file and insert | `init.lua` |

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

Neovim 0.12 defaults, not remapped. Active in any buffer with a language server (gopls, vtsls, lua_ls).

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
| `<C-s>` | i | signature help |
| `]d`, `[d` | n | next, previous diagnostic |
| `<leader>uh` | n | toggle inlay hints (custom, `after/plugin/lsp.lua`) |

## Completion

Keys follow VSCode. `<Tab>` tries each action in order: accept the menu item, jump to the next snippet placeholder, insert a tab.

| Keys | Mode | Action | Defined in |
|---|---|---|---|
| `<Tab>` | i | accept menu item, else next snippet placeholder, else tab | `after/plugin/blink.lua` |
| `<CR>` | i | accept menu item, else newline | blink enter preset |
| `<Up>`, `<Down>` | i | previous, next item | blink enter preset |
| `<C-n>`, `<C-p>` | i | next, previous item | blink enter preset |
| `<C-y>` | i | accept item | `after/plugin/blink.lua` |
| `<C-space>` | i | open completion menu | blink enter preset |
| `<C-e>` | i | close menu | blink enter preset |
| `<C-b>`, `<C-f>` | i | scroll docs popup | blink enter preset |
| `<C-k>` | i | signature help | blink enter preset |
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
