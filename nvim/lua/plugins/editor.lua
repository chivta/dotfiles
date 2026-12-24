return {
  { "OXY2DEV/markview.nvim", lazy = false },
  "tpope/vim-rsi",
  "HiPhish/rainbow-delimiters.nvim",
  {
    "nvim-treesitter/nvim-treesitter",
    opts = { ensure_installed = { "css", "dockerfile", "sql" } },
  },
}
