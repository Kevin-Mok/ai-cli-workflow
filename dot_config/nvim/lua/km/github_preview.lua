local M = {}
function M.setup()
  require("github-preview").setup({
    single_file = true,
    theme = { name = "dark", high_contrast = false },
    cursor_line = { disable = true },
    scroll = { disable = false, top_offset_pct = 50 },
  })
end
return M
