-- Live Markdown preview rendered by `glow` in a split to the right.
-- <leader>cg (in a Markdown buffer) or :Glow toggles it, `q` closes it.

local api = vim.api
local group = api.nvim_create_augroup("glow_preview", { clear = true })
local timer = assert(vim.uv.new_timer())
local generation = 0 -- drops the output of outdated glow runs
local state = {} -- src, win, buf, chan, width, to_top

local function is_open()
  return state.win ~= nil and api.nvim_win_is_valid(state.win)
end

local function is_markdown(buf)
  return vim.bo[buf].buftype == "" and vim.bo[buf].filetype:match("^markdown") ~= nil
end

local function close()
  timer:stop()
  generation = generation + 1
  local win, buf = state.win, state.buf
  state = {}
  api.nvim_clear_autocmds({ group = group })
  if win and api.nvim_win_is_valid(win) then
    pcall(api.nvim_win_close, win, true)
  end
  if buf and api.nvim_buf_is_valid(buf) then
    pcall(api.nvim_buf_delete, buf, { force = true })
  end
end

local function render()
  if not is_open() or not api.nvim_buf_is_valid(state.src) then
    return
  end
  generation = generation + 1
  local current = generation
  state.width = api.nvim_win_get_width(state.win)

  local cmd = { "glow", "--style", vim.o.background, "--width", tostring(state.width) }
  vim.list_extend(cmd, { "--images=false", "--pager=false", "--tui=false", "-" })
  local input = table.concat(api.nvim_buf_get_lines(state.src, 0, -1, false), "\n") .. "\n"

  vim.system(cmd, { stdin = input, text = true }, function(result)
    vim.schedule(function()
      if current ~= generation or not is_open() then
        return
      end
      local output = result.code == 0 and result.stdout or result.stderr
      local view = not state.to_top and api.nvim_win_call(state.win, vim.fn.winsaveview)
      state.to_top = false
      -- Clear the screen and scrollback, then draw the new output.
      api.nvim_chan_send(state.chan, "\27[H\27[2J\27[3J" .. output:gsub("\n", "\r\n"))
      -- The terminal buffer updates asynchronously, so restore the scroll position afterwards.
      vim.defer_fn(function()
        if current == generation and is_open() then
          api.nvim_win_call(state.win, function()
            vim.fn.winrestview(view or { lnum = 1, col = 0, topline = 1 })
          end)
        end
      end, 30)
    end)
  end)
end

local function schedule_render()
  timer:stop()
  timer:start(200, 0, vim.schedule_wrap(render))
end

local function open()
  local src = api.nvim_get_current_buf()
  if not is_markdown(src) then
    return vim.notify("Glow: not a Markdown buffer", vim.log.levels.WARN)
  end
  if vim.fn.executable("glow") == 0 then
    return vim.notify("Glow: `glow` is not in PATH", vim.log.levels.ERROR)
  end

  state.src, state.to_top = src, true
  state.buf = api.nvim_create_buf(false, true)
  state.win = api.nvim_open_win(state.buf, false, { split = "right", win = 0 })
  state.chan = api.nvim_open_term(state.buf, {})
  for name, value in pairs({
    number = false,
    relativenumber = false,
    signcolumn = "no",
    statuscolumn = "",
    foldcolumn = "0",
    wrap = false,
    spell = false,
    list = false,
    winfixbuf = true,
  }) do
    api.nvim_set_option_value(name, value, { win = state.win, scope = "local" })
  end
  vim.keymap.set("n", "q", close, { buffer = state.buf, desc = "Close Glow Preview" })
  vim.keymap.set("n", "<leader>cg", close, { buffer = state.buf, desc = "Close Glow Preview" })

  api.nvim_create_autocmd({ "TextChanged", "TextChangedI", "TextChangedP", "BufWritePost" }, {
    group = group,
    callback = function(ev)
      if ev.buf == state.src then
        schedule_render()
      end
    end,
  })
  -- Follow along when another Markdown buffer is entered.
  api.nvim_create_autocmd("BufEnter", {
    group = group,
    callback = function(ev)
      if ev.buf ~= state.src and is_markdown(ev.buf) then
        state.src, state.to_top = ev.buf, true
        schedule_render()
      end
    end,
  })
  api.nvim_create_autocmd("WinResized", {
    group = group,
    callback = function()
      if is_open() and api.nvim_win_get_width(state.win) ~= state.width then
        schedule_render()
      end
    end,
  })
  api.nvim_create_autocmd("WinClosed", {
    group = group,
    pattern = tostring(state.win),
    callback = function()
      vim.schedule(close)
    end,
  })
  -- Don't let the preview keep Neovim open when quitting the last editing window.
  api.nvim_create_autocmd("QuitPre", {
    group = group,
    callback = function()
      local quitting = api.nvim_get_current_win()
      local others = vim.tbl_filter(function(win)
        return win ~= quitting and win ~= state.win and api.nvim_win_get_config(win).relative == ""
      end, api.nvim_tabpage_list_wins(0))
      if quitting == state.win or #others > 0 then
        return
      end
      close()
    end,
  })

  render()
end

local function toggle()
  if is_open() then
    close()
  else
    open()
  end
end

return {
  {
    "glow-preview",
    virtual = true, -- local code, nothing to install
    cmd = "Glow",
    keys = {
      { "<leader>cg", toggle, ft = { "markdown", "markdown.mdx" }, desc = "Glow Preview (right)" },
    },
    config = function()
      api.nvim_create_user_command("Glow", toggle, { desc = "Toggle Glow Markdown preview" })
    end,
  },
}
