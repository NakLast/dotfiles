-- Make the explorer, find file and grep see-through like the editor, so kitty/Hyprland blur
-- shows behind them. Other pickers and popups keep their solid background, except which-key
-- (see colorsheme.lua).
local function transparent_layout(layout)
  local clear = "NormalFloat:Normal,NormalNC:Normal,FloatBorder:WinSeparator,FloatTitle:Title,FloatFooter:Title"
  local function walk(node)
    if node.box or node.win then
      local defaults = ""
      if node.win == "input" then
        defaults = Snacks.picker.highlight.winhl("SnacksPickerInput")
      elseif node.win == "list" then
        defaults = Snacks.picker.highlight.winhl("SnacksPickerList", { CursorLine = "Visual" })
      elseif node.win == "preview" then
        defaults = Snacks.picker.highlight.winhl("SnacksPickerPreview", { CursorLine = "Visual" })
      end
      local winhighlight = Snacks.util.winhl(defaults, clear)
      local parts = {}
      for from, to in pairs(winhighlight) do
        parts[#parts + 1] = from .. ":" .. to
      end
      node.wo = vim.tbl_extend("force", node.wo or {}, { winhighlight = table.concat(parts, ",") })
    end
    for _, child in ipairs(node) do
      walk(child)
    end
  end
  walk(layout.layout)
end

return {
  {
    "folke/snacks.nvim",
    opts = {
      picker = {
        sources = {
          explorer = {
            layout = {
              layout = {
                position = "right",
              },
              config = transparent_layout,
            },
          },
          files = {
            layout = { config = transparent_layout },
          },
          grep = {
            layout = { config = transparent_layout },
          },
        },
      },
      terminal = {
        win = {
          position = "float",
          border = "rounded",
          height = 0.8,
          width = 0.8,
        },
      },
    },
  },
}
