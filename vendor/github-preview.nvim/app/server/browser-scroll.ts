import type { GithubPreview } from "../github-preview.ts";

const LUA = `
local path, line = ...
for _, win in ipairs(vim.api.nvim_list_wins()) do
  local buf = vim.api.nvim_win_get_buf(win)
  if vim.api.nvim_buf_get_name(buf) == path then
    local max = vim.api.nvim_buf_line_count(buf)
    vim.api.nvim_win_set_cursor(win, { math.max(1, math.min(line, max)), 0 })
    vim.api.nvim_win_call(win, function() vim.cmd("normal! zz") end)
    return
  end
end
`;

export async function applyBrowserScroll(app: GithubPreview, line: number): Promise<void> {
   await app.nvim.call("nvim_exec_lua", [LUA, [app.root + app.currentPath, line]]);
   app.suppressCursorUntil = Date.now() + 300;
}
