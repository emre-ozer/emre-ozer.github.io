local equation_numbers = {}
local next_number = 0


-- First pass: find and number labelled display equations.
local function number_equations(doc)
    return doc:walk {
        Para = function(el)

            -- Look for:
            --
            -- $$
            -- equation
            -- $$ {#eq:name}
            --
            if #el.content == 3
                and el.content[1].t == "Math"
                and el.content[1].mathtype == "DisplayMath"
                and el.content[2].t == "Space"
                and el.content[3].t == "Str"
            then
                local id = el.content[3].text:match(
                    "^%{#(eq:[%w_:%-%.]+)%}$"
                )

                if id then
                    next_number = next_number + 1
                    equation_numbers[id] = next_number

                    local equation = el.content[1]

                    -- Ask Pandoc to render the equation as MathML.
                    local math_doc = pandoc.Pandoc({
                        pandoc.Para({ equation })
                    })

                    local math_html = pandoc.write(
                        math_doc,
                        "html5",
                        { mathml = true }
                    )

                    local html = string.format(
                        '<div id="%s" class="equation">%s' ..
                        '<span class="equation-number">(%d)</span></div>',
                        id,
                        math_html,
                        next_number
                    )

                    return pandoc.RawBlock("html", html)
                end
            end

            return el
        end
    }
end


-- Turn @eq:name into a hyperlink to the equation.
local function equation_reference(el)

    if #el.citations ~= 1 then
        return nil
    end

    local citation = el.citations[1]
    local id = citation.id

    if not id:match("^eq:") then
        return nil
    end

    local number = equation_numbers[id]

    if not number then
        error("Unknown equation reference: " .. id)
    end

    return pandoc.Link(
        pandoc.Str("(" .. number .. ")"),
        "#" .. id
    )
end


function Pandoc(doc)

    -- Number equations first.
    doc = number_equations(doc)

    -- Then resolve references.
    doc = doc:walk {
        Cite = equation_reference
    }

    return doc
end


return {
    Pandoc = Pandoc
}