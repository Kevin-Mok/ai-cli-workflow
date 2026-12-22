local M = {}
function M.setup()
  require("github-preview").setup({
    -- Keep repo navigation and relative links working; the Explorer sidebar
    -- is already removed in this fork, so single-file mode only disabled links.
    single_file = false,
    theme = { name = "dark", high_contrast = false },
    cursor_line = { disable = true },
    scroll = { disable = false, top_offset_pct = 50 },
  })
end
return M
