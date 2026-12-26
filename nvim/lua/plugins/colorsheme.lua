return {
  "catppuccin/nvim",
  name = "catppuccin",
  priority = 1000,
  opts = {
    transparent_background = true,
    -- Make the <space> menu (which-key) see-through like find file and the explorer.
    custom_highlights = function(colors)
      return {
        WhichKey = { fg = colors.text },
        WhichKeyNormal = { link = "Normal" },
        WhichKeyBorder = { link = "WinSeparator" },
        WhichKeyTitle = { link = "Title" },
      }
    end,
  },
}
