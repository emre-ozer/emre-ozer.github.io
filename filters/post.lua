-- Scroll wide displays independently of the text and equation number.
function Math(el)
    if el.mathtype == "DisplayMath" then
        return pandoc.Span(el, pandoc.Attr("", {"formula"}))
    end
end

-- Run after citeproc so only articles with a bibliography get a heading.
function Div(div)
    if div.identifier == "refs" and #div.content > 0 then
        local heading = pandoc.Header(2, "References", pandoc.Attr("references", {"unnumbered"}))
        return {heading, div}
    end
end

function Pandoc(doc)
    local meta = doc.meta
    -- Pandoc generates the TOC, but the template only shows it on request.
    meta["show-toc"] = meta.toc == true and doc.blocks:find_if(function(block)
        return block.t == "Header"
    end) ~= nil
    -- Preserve article title anchors when moving the heading into the template.
    local title = pandoc.utils.stringify(meta.title)
    meta["title-id"] = title:lower():gsub("[^%w%s_%-%.]", ""):gsub("%s+", "-")
    doc.meta = meta
    return doc
end
