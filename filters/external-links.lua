function Link(el)
    if el.target:match("%.pdf$") then
        el.attributes.target = "_blank"
        el.attributes.rel = "noopener"
    end
    return el
end
