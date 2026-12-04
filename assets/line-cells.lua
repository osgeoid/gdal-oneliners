--[[
Cells that start with %%line (or %%line live) hold command lines for a terminal (src/oneline.py runs them in a notebook). On the
website, drop that first line and mark the block as shell code, so the copy button gives exactly what to paste.
]]
function CodeBlock(el)
  local rest, found = el.text:gsub("^%%%%line[^\r\n]*\r?\n", "")
  if found == 0 then return nil end
  el.text = rest
  local classes = pandoc.List({ "bash" })
  for _, c in ipairs(el.classes) do
    if c ~= "python" then classes:insert(c) end
  end
  el.classes = classes
  return el
end
