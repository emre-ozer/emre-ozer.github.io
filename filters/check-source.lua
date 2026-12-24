-- Check the Markdown AST before equation numbering or citation processing.
local function reject_raw(el)
    if el.format ~= "html" then return end
    error("Unexpected raw " .. el.format .. " in Markdown: " .. el.text:sub(1, 80))
end

local function count_math(doc)
    local count = 0
    doc:walk { Math = function() count = count + 1 end }
    return count
end

return function(doc, source, path)
    doc:walk { RawInline = reject_raw, RawBlock = reject_raw }
    -- The default reader discards the backslashes in legacy math delimiters.
    -- Ask Pandoc to distinguish them from examples in code and escaped text.
    if source:find("\\(", 1, true) or source:find("\\[", 1, true) then
        local legacy = pandoc.read(source, "markdown+tex_math_single_backslash")
        if count_math(legacy) > count_math(doc) then
            error(path .. ": Legacy math delimiters: use $...$ or $$...$$")
        end
    end
end
