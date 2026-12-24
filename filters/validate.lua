local check_source = dofile("filters/check-source.lua")

local function validate(doc)
    local title = pandoc.utils.stringify(doc.meta.title or "")
    if not title:match("%S") then
        error("Missing title in Markdown metadata")
    end

    local has_body = false
    for _, block in ipairs(doc.blocks) do
        if block.t ~= "Header" and block.t ~= "HorizontalRule" and block.t ~= "RawBlock" then
            has_body = true
            break
        end
    end
    if not has_body then error("Empty page: " .. title) end

    local path = PANDOC_STATE.input_files[#PANDOC_STATE.input_files]
    local file = assert(io.open(path, "r"))
    local source = file:read("*a")
    file:close()
    check_source(doc, source, path)
end

return {{ Pandoc = validate }}
