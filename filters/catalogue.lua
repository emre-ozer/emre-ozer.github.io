-- Build the homepage with native Pandoc blocks, keeping formatting in titles.
local function read(path)
    local file = assert(io.open(path, "r"))
    local text = file:read("*a")
    file:close()
    return text
end

local check_source = dofile("filters/check-source.lua")
local drafts = pandoc.List()
local breadcrumbs = {}
local macros = read("math/macros.tex") .. "\n\n"

local function metadata(item)
    local doc = pandoc.Pandoc({})
    if item.source then
        local source = macros .. read(item.source)
        local ok, result = pcall(pandoc.read, source, "markdown+latex_macros")
        if not ok then error(item.source .. ": " .. tostring(result)) end
        doc = result
        if not item.url then check_source(doc, source, item.source) end
    end
    local meta = doc.meta
    if meta.draft ~= nil then
        if not item.url or type(meta.draft) ~= "boolean" then
            error(item.source .. ": draft must be a boolean on an article")
        end
        if meta.draft then
            drafts:insert(item.source)
            return false
        end
    end
    item.title = meta.title or (item.fallback and pandoc.Inlines(item.fallback))
    if pandoc.utils.type(item.title) ~= "Inlines" or
        not pandoc.utils.stringify(item.title):match("%S") then
        error(item.source .. ": Missing title in Markdown metadata")
    end
    item.name = pandoc.text.lower(pandoc.utils.stringify(item.title))
    item.order = math.huge
    if meta.order ~= nil then
        local value = pandoc.utils.stringify(meta.order)
        if not value:match("^%d+$") then error(item.source .. ": expected integer order") end
        item.order = tonumber(value)
    end
    if not item.url then item.intro = doc.blocks end
    return true
end

local function before(a, b)
    if a.order ~= b.order then return a.order < b.order end
    if a.name ~= b.name then return a.name < b.name end
    return (a.url or a.slug) < (b.url or b.slug)
end

local function prepare(folder)
    folder.articles = pandoc.List(folder.articles):filter(metadata)
    folder.children = pandoc.List(folder.children):filter(function(child)
        metadata(child)
        return prepare(child)
    end)
    table.sort(folder.articles, before)
    table.sort(folder.children, before)
    return #folder.articles + #folder.children > 0
end

local anchors = {}
local function append(blocks, folder, level, trail)
    if #folder.articles > 0 then
        local items = {}
        local paragraph = #folder.articles == 1 and pandoc.Plain or pandoc.Para
        for _, article in ipairs(folder.articles) do
            breadcrumbs[article.source] = trail
            table.insert(items, {paragraph(pandoc.Link(article.title, article.url))})
        end
        blocks:insert(pandoc.BulletList(items))
    end
    for _, child in ipairs(folder.children) do
        local slug = child.slug:gsub("%s+", "-")
        local id, suffix = slug, 1
        while anchors[id] do
            id = slug .. "-" .. suffix
            suffix = suffix + 1
        end
        anchors[id] = true
        blocks:insert(pandoc.Header(level, child.title, pandoc.Attr(id)))
        blocks:extend(child.intro)
        -- Reuse the resolved anchor, including any suffix for duplicate slugs.
        local link = pandoc.Link(child.title, "/#" .. id)
        local path = pandoc.List{table.unpack(trail)}
        path:insert(pandoc.write(pandoc.Pandoc({pandoc.Plain(link)}), "html5",
            pandoc.WriterOptions{html_math_method = "mathml"}))
        append(blocks, child, level + 1, path)
    end
end

function Pandoc(doc)
    local staging = pandoc.path.directory(PANDOC_STATE.output_file) .. "/../"
    local tree = pandoc.json.decode(read(staging .. "catalogue.json"))
    prepare(tree)
    doc:walk { Header = function(h) anchors[h.identifier] = true end }
    append(doc.blocks, tree, 2, pandoc.List())
    local file = assert(io.open(staging .. "navigation.json", "w"))
    file:write(pandoc.json.encode({drafts = drafts, breadcrumbs = breadcrumbs}))
    file:close()
    return doc
end
