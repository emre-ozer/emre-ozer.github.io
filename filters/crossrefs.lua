-- Prefixes are reserved for local references. Other citations go to Citeproc.
local kinds = {
    eq = "equation", fig = "figure", sec = "section",
    def = "definition", thm = "theorem", lem = "lemma", prop = "proposition",
    cor = "corollary", conj = "conjecture", ax = "axiom", claim = "claim",
    fact = "fact", ex = "example", exer = "exercise",
}
local environments = {
    proof = false, solution = false, remark = false, note = false, disclaimer = false,
}
for prefix, kind in pairs(kinds) do
    if prefix ~= "eq" and prefix ~= "fig" and prefix ~= "sec" then
        environments[kind] = prefix
    end
end

local section, counters, labels = 0, {}, {}
local position = 0

local function register(id, prefix, number)
    if id == "" then return end
    if id:match("^([^:]+):.+") ~= prefix then
        error("Expected " .. prefix .. ": label for " .. kinds[prefix] .. ": " .. id)
    end
    if labels[id] then error("Duplicate " .. kinds[prefix] .. " label: " .. id) end
    position = position + 1
    labels[id] = {number = number, prefix = prefix, position = position}
end

local function next_number(prefix, id)
    counters[prefix] = (counters[prefix] or 0) + 1
    local number = tostring(counters[prefix])
    if section > 0 then number = section .. "." .. number end
    if prefix == "eq" then number = "(" .. number .. ")" end
    register(id, prefix, number)
    return number
end

-- Pandoc numbers the headings and TOC. Subheadings share the parent counters.
local function unnumbered(h)
    if not h.classes:includes("unnumbered") then
        h.classes:insert("unnumbered")
        return h
    end
end

local function heading(h)
    if h.level == 2 and not h.classes:includes("unnumbered") then
        section, counters = section + 1, {}
        if h.identifier:match("^sec:") then
            register(h.identifier, "sec", tostring(section))
        end
    end
end

local function equation(p)
    local m, space, label = p.content[1], p.content[2], p.content[3]
    if #p.content ~= 3 or m.t ~= "Math" or m.mathtype ~= "DisplayMath"
        or space.t ~= "Space" or label.t ~= "Str" then return end
    local id = label.text:match("^%{#(eq:[%w_:%-%.]+)%}$")
    if not id then return end
    local number = pandoc.Span(next_number("eq", id), pandoc.Attr("", {"equation-number"}))
    -- Keep Math in the tree for Pandoc's MathML writer.
    return pandoc.Div({pandoc.Para(m), pandoc.Plain(number)}, pandoc.Attr(id, {"equation"}))
end

local function prepend(blocks, label)
    local first = blocks[1]
    if first and (first.t == "Para" or first.t == "Plain") then
        first.content:insert(1, pandoc.Space())
        first.content:insert(1, label)
    else
        blocks:insert(1, pandoc.Para(label))
    end
end

local function figure(f)
    -- For implicit figures Pandoc puts the ID on Figure and classes on Image.
    local first = f.content[1]
    local image = first and first.t == "Plain" and first.content[1]
    if f.classes:includes("unnumbered") or
        (image and image.t == "Image" and image.classes:includes("unnumbered")) then return end
    local number = next_number("fig", f.identifier)
    prepend(f.caption.long, pandoc.Strong("Figure " .. number .. "."))
    return f
end

local function environment(div)
    local kind = div.classes:find_if(function(c) return environments[c] ~= nil end)
    if not kind then return end
    local prefix = environments[kind]
    local name = kind:gsub("^%l", string.upper)
    if prefix and not div.classes:includes("unnumbered") then
        name = name .. " " .. next_number(prefix, div.identifier)
    end
    local title = div.attributes.title
    if title then
        name = name .. " (" .. title .. ")"
        div.attributes.title = nil
    end
    local style = prefix and pandoc.Strong or pandoc.Emph
    prepend(div.content, style(name .. "."))
    return div
end

local function reference(cite)
    local result = pandoc.Inlines{}
    local group
    for i, citation in ipairs(cite.citations) do
        local id = citation.id
        local prefix = id:match("^([^:]+):")
        if kinds[prefix] then
            if i > 1 and group ~= prefix then error("Mixed reference group: " .. id) end
            group = prefix
            if #citation.prefix > 0 or #citation.suffix > 0 then
                error("Write surrounding text outside the reference group: " .. id)
            end
            if not labels[id] then error("Unknown " .. kinds[prefix] .. " reference: " .. id) end
            if i > 1 then
                result:insert(pandoc.Str(","))
                result:insert(pandoc.Space())
            end
            result:insert(pandoc.Link(pandoc.Str(labels[id].number), "#" .. id))
        elseif group then
            error("Mixed reference group: " .. id)
        end
    end
    if group then return result end
end

-- Pandoc parses @eq:a--@eq:b as two citations separated by an en dash.
-- Check the pair after Cite has produced links, leaving the dash in place.
local function check_ranges(inlines)
    for i = 2, #inlines - 1 do
        local dash = inlines[i]
        if dash.t == "Str" and dash.text == "–" then
            local left, right = inlines[i-1], inlines[i+1]
            if left.t == "Link" and right.t == "Link" then
                local a = labels[left.target:match("^#(.+)")]
                local b = labels[right.target:match("^#(.+)")]
                if a and b and (a.prefix ~= b.prefix or a.position >= b.position) then
                    error("Invalid reference range: " .. left.target .. "–" .. right.target)
                end
            end
        end
    end
end

function Pandoc(doc)
    local handle_heading
    if PANDOC_WRITER_OPTIONS.number_sections then
        handle_heading = doc.meta["number-sections"] == true and heading or unnumbered
    end
    doc = doc:walk {
        traverse = "topdown", Header = handle_heading, Para = equation,
        Figure = figure, Div = environment,
    }
    return doc:walk { Cite = reference, Inlines = check_ranges }
end
