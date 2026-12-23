return {
  {
    "nvim-tree/nvim-tree.lua",
    lazy = false,
    opts = {
      hijack_directories = { enable = true, auto_open = true },
      filters = {
        dotfiles = false,
        git_ignored = false,
      },
    },
  },
}
