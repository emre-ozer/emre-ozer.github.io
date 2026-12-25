# Personal website

The site builds with Python 3.9+ (standard library only), Make and Pandoc
with Lua support. The current build was tested with Python 3.13 and Pandoc 3.10.1.

## Local commands

| Command | Effect |
| --- | --- |
| `make` or `make help` | List all available commands and their descriptions. |
| `make build` | Build and validate the site, replacing `public/` only on success. |
| `make check` | Build and validate a temporary copy without changing `public/`. |
| `make test` | Run the regression tests against small disposable sites. |
| `make serve` | Build the site and serve it on localhost in the foreground. |
| `make clean` | Delete the generated `public/` directory. |
| `make publish` | Fast-forward `main` to `draft`, push `main` to GitHub and return to `draft`. |

Run `make serve` and open [the local preview](http://127.0.0.1:8000/) in
your browser. If the port is busy, use `make serve PORT=8001` and open
`http://127.0.0.1:8001/`. After editing, run `make build` in a second
terminal and refresh the page. Press `Ctrl+C` to stop the server.

## Publishing

Write and commit articles on `draft`. [GitHub Actions](.github/workflows/validate.yml)
tests, builds, validates and packages the site on pushes to `draft` and
`main`. Only a successful build on `main` deploys to
[GitHub Pages](https://emre-ozer.github.io/).

After pushing `draft` and checking its build, run this from a clean working
tree on `draft`.

```sh
make publish
```

The command publishes committed changes only. It returns to `draft` even
if the push fails. A successful push starts the deployment workflow.
Check [GitHub Actions](https://github.com/emre-ozer/emre-ozer.github.io/actions)
for the result.

The `legacy-html` tag preserves the original hand-written website.

The generated `public/` directory is ignored by Git. Edit Markdown in
`content/` and put original assets in `static/`.

## Writing a post

1. Create a Markdown file under `content/posts/` with a YAML title and body text.
2. Put images and documents in `static/` and link them from the site root, e.g. `/images/example.svg`.
3. Run `make check` before committing your source files. Use `make serve` to preview locally.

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

## Homepage catalogue

The build finds posts recursively and adds links to the homepage.
For example, `content/posts/mathematics/example.md` appears under
Mathematics at `/posts/mathematics/example/`. The YAML title supplies
the link text, including any emphasis or maths. Keep the PDF collection
and other handwritten homepage material in `content/index.md`.

Folders create subject headings. Each article links back to its subjects
through breadcrumbs generated from the same headings and anchors.
A folder named `quantum-gravity`
defaults to “Quantum Gravity”. To customise its title, position or
introduction, add an optional `_index.md` inside that folder.

```markdown
---
title: Quantum Gravity
order: 1
---

Notes on black holes and holography.
```

- Direct articles appear first, followed by nested subjects. Neither
  subject folders nor their `_index.md` files generate separate pages.
- Within each group, set an optional non-negative integer `order` in
  the article or subject YAML. Lower values come first. Unordered
  entries follow, sorted by title. Ties use title then path.
- Add `draft: true` to an article to skip its page and catalogue link.
  Subjects with no published articles are hidden. Remove the field to
  publish. Draft sources remain in the repository and static files are
  still copied.

## Numbering and references

By default, headings and TOC entries are unnumbered. Equations, figures
and each kind of mathematical statement count independently across the
whole article. Set `number-sections: true` in the YAML to number headings
and use section-based counters. This works independently of `toc`.

```yaml
---
title: Pricing
toc: true
number-sections: true
---
```

Omit `number-sections` or set it to `false` for the default. Use ordinary
links such as `[Pricing](#sec:pricing)` for unnumbered headings.

With section numbering enabled, each numbered
`##` section restarts the counters for equations, figures and each kind of
mathematical statement. Subsections share their parent section's counters.
Before the first section, or in an article without sections, numbers have
no section prefix. The homepage and bibliography remain unnumbered.

Write the surrounding words yourself. In section 2, the first labelled
equation is linked as (2.1), the first figure as 2.1 and the first theorem
as 2.1. Forward references work anywhere in the same article.

```markdown
## Pricing {#sec:pricing}

See section @sec:pricing, figure @fig:spot and theorem @thm:price.

![Option price as a function of spot.](/images/spot.svg){#fig:spot width=600}

::: {.theorem #thm:price title="Option price"}
The option price is non-negative.
:::

::: {.proof}
The payoff is non-negative, so its discounted expectation is non-negative.
:::
```

Standalone figures and numbered environments only need an ID if you want
to reference them. Use `.unnumbered` to skip a number. Keep the caption
free of manual numbering and styling. Inline images are unaffected.
Environment titles are optional plain text. Regular Markdown, mathematics,
references and nested divisions work in the body.

| Element | Label prefix |
| --- | --- |
| Labelled display equation, standalone figure, numbered `##` heading | `eq:`, `fig:`, `sec:` |
| `.definition`, `.theorem`, `.lemma`, `.proposition`, `.corollary` | `def:`, `thm:`, `lem:`, `prop:`, `cor:` |
| `.conjecture`, `.axiom`, `.claim`, `.fact` | `conj:`, `ax:`, `claim:`, `fact:` |
| `.example`, `.exercise` | `ex:`, `exer:` |
| `.proof`, `.solution`, `.remark`, `.note`, `.disclaimer` | Unnumbered |

These prefixes are reserved for local references. For a list, write
`figures @fig:a and @fig:b` or use `[@fig:a; @fig:b; @fig:c]` for a
comma-separated group. Write `@eq:a--@eq:c` for a range with linked
endpoints in document order. Keep each group or range to one kind of
element and put bibliography citations in their own brackets.
See the [cross-reference fixture](tests/fixtures/crossrefs.md) for examples.
