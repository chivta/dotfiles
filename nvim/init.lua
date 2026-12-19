require("config")

vim.pack.add({
    "https://github.com/OXY2DEV/markview.nvim",
    -- master is archived and breaks on nvim 0.12 (query directives use the
    -- removed `all = false` mode); main is the maintained branch.
    { src = "https://github.com/nvim-treesitter/nvim-treesitter", version = "main" },
    "https://github.com/nvim-lua/plenary.nvim",
    "https://github.com/nvim-telescope/telescope.nvim",
    "https://github.com/rose-pine/neovim",
    "https://github.com/lewis6991/gitsigns.nvim",
    "https://github.com/folke/which-key.nvim",
    "https://github.com/neovim/nvim-lspconfig",
    "https://github.com/mason-org/mason.nvim",
    -- A release tag lets blink download its prebuilt Rust fuzzy matcher.
    { src = "https://github.com/saghen/blink.cmp", version = vim.version.range("1.*") },
    -- blink's snippets source loads these on its own (cl -> console.log, ...).
    "https://github.com/rafamadriz/friendly-snippets",
    "https://github.com/stevearc/conform.nvim",
    "https://github.com/mfussenegger/nvim-lint",
    "https://github.com/stevearc/oil.nvim",
    "https://github.com/tpope/vim-rsi",
    "https://github.com/windwp/nvim-autopairs",
    "https://github.com/HiPhish/rainbow-delimiters.nvim",
})

vim.keymap.set("v", "<Esc>[25;5~", '"+y', { noremap = true, silent = true })

vim.keymap.set("n", "<leader>o", "Go", { desc = "Append line at EOF and insert" })
vim.keymap.set("n", "<C-s>", vim.lsp.buf.signature_help)
