# Personal website

The site builds with Python 3.9+ (standard library only), Make and Pandoc
with Lua support. The current build was tested with Python 3.13 and Pandoc 3.10.1.

| Command | Effect |
| --- | --- |
| `make check` | Build and validate a temporary copy without changing `public/`. |
| `make test` | Run the regression tests against small disposable sites. |
| `make build` | Replace `public/` only after the whole site passes validation. |
| `make serve` | Build, serve on port 8000 and open the browser on macOS. |

## Writing a post

1. Create a Markdown file under `content/posts/` with a YAML title and body text.
2. Link the post from `content/index.md`. For example, `content/posts/mathematics/example.md` becomes `/posts/mathematics/example/`.
3. Put images and documents in `static/` and link them from the site root, e.g. `/images/example.svg`.
4. Run `make check` while editing and `make build` before committing the source and generated files.

Write the title once in YAML. The template uses it for the browser title
and the article heading. Start sections at `##`. Add `toc: true` for a
linked table of contents, or omit it for short posts.

```markdown
---
title: "Pricing: a worked example"
toc: true
---

## Setup

Let $x \in \R$. Consider the derivative $\pdv{V}{t}$.
```

Pandoc reads [math/macros.tex](math/macros.tex) before each Markdown
file. Use `\pdv{V}{t}`, `\dv{x}{t}`, `\E`, `\R` and `\Q` directly in math.
Define additional shared commands there with `\newcommand`. Keep this
file to definitions supported by Pandoc and test with `make check`.

Use `$...$` for inline math and `$$...$$` for display math. Give a numbered
equation its own paragraph and place the label on the closing line.

```markdown
See @eq:identity.

$$
e^{i\pi} + 1 = 0
$$ {#eq:identity}
```

Labels must be unique within a page. Add citation keys to `references.bib`
and cite them as `[@key]`. Citations link to an automatically generated
References section. Omit the manual heading and `link-citations` setting.
See [the math fixture](tests/fixtures/math.md)
for more examples.

Pandoc warnings fail the build. Raw HTML and legacy math delimiters are
rejected in article prose. Use code spans or fenced code blocks for literal
examples. Link checks are offline, covering local files and HTML fragments.
