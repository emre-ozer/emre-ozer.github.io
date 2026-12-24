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

local function validate(doc)
    local title = pandoc.utils.stringify(doc.meta.title or "")
    if not title:match("%S") then
        error("Missing title in Markdown metadata")
    end

    doc:walk { RawInline = reject_raw, RawBlock = reject_raw }
    local has_body = false
    for _, block in ipairs(doc.blocks) do
        if block.t ~= "Header" and block.t ~= "HorizontalRule" and block.t ~= "RawBlock" then
            has_body = true
            break
        end
    end
    if not has_body then error("Empty page: " .. title) end

    -- The default reader discards the backslashes in legacy math delimiters.
    -- Ask Pandoc to distinguish them from examples in code and escaped text.
    local file = assert(io.open(PANDOC_STATE.input_files[#PANDOC_STATE.input_files], "r"))
    local source = file:read("*a")
    file:close()
    if source:find("\\(", 1, true) or source:find("\\[", 1, true) then
        local legacy = pandoc.read(source, "markdown+tex_math_single_backslash")
        if count_math(legacy) > count_math(doc) then
            error("Legacy math delimiters: use $...$ or $$...$$")
        end
    end
end

return {{ Pandoc = validate }}
