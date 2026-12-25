"""Exercise the real Pandoc pipeline on a small, disposable website."""

from html import unescape
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from build import publish
from validate import Page, ValidationError, validate_site

ROOT = Path(__file__).resolve().parents[1]
HOME = "---\ntitle: Home\n---\n\nWelcome.\n"
HEADER = "---\ntitle: Article\n---\n\n"


class BuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for filename in ("build.py", "validate.py"):
            shutil.copy(ROOT / filename, self.root)
        for directory in ("templates", "filters", "math"):
            shutil.copytree(ROOT / directory, self.root / directory)
        (self.root / "static").mkdir()
        (self.root / "static/style.css").touch()
        (self.root / "references.bib").write_text(
            "@book{example, author={Smith, A.}, title={Example}, year={2023}}\n"
        )
        self.home = self.root / "content/index.md"
        self.source = self.root / "content/posts/article.md"
        self.source.parent.mkdir(parents=True)
        self.home.write_text(HOME)
        self.source.write_text(HEADER + "Body")
        self.public = self.root / "public"
        self.public.mkdir()
        self.old = self.public / "index.html"
        self.old.write_text("previous build")

    def run_build(self, *args, error=None):
        result = subprocess.run(
            [sys.executable, self.root / "build.py", *args],
            cwd=self.root.parent, capture_output=True, text=True,
        )
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        if error or "--check" in args:
            self.assertEqual(self.old.read_text(), "previous build")
            self.assertEqual(list(self.public.iterdir()), [self.old])
        self.assertFalse(list(self.root.glob(".build-*")))

    def test_math_and_citations(self):
        shutil.copy(ROOT / "tests/fixtures/math.md", self.source)
        self.run_build()
        html = (self.public / "posts/article/index.html").read_text()
        self.assertEqual(html.count('<math display="block"'), 3)
        self.assertEqual(html.count('class="formula"><math display="block"'), 3)
        self.assertEqual(html.count('<math display="inline"'), 4)
        self.assertIn('<mtable displaystyle="true">', html)
        self.assertIn('<mfrac>', html)
        self.assertIn('href="#eq:matrix">(1)</a>', html)
        self.assertIn('href="#eq:aligned">(2)</a>', html)
        self.assertIn('href="#ref-example"', html)
        self.assertIn('vector<double> values;', unescape(re.sub('<[^>]*>', '', html)))
        self.assertNotIn('class="math inline"', html)

        self.assertEqual(html.count('id="references"'), 1)
        self.assertNotIn('<nav', html)

    def test_authoring_defaults(self):
        self.source.write_text(HEADER + "## Section\n\nBody")
        self.run_build()
        html = (self.public / "posts/article/index.html").read_text()
        self.assertEqual(html.count("<h1 "), 1)
        self.assertIn('<h1 id="article">Article</h1>', html)
        self.assertNotIn('<nav', html)
        self.assertNotIn('id="references"', html)
        self.assertNotIn('id="refs"', html)

    def test_shared_macros_and_generated_toc(self):
        self.source.write_text(r"""---
title: Test $1/x$
toc: true
---

## Derivatives

$$
\pdv{V}{t} + \dv{x}{t}
$$ {#eq:derivative}

See @eq:derivative and [@example].

## Spaces

$\E[X]$, $\R$ and $\Q$.
""")
        self.run_build()
        html = (self.public / "posts/article/index.html").read_text()
        self.assertIn("<title>Test 1/x</title>", html)
        self.assertIn("<math ", html.split("</h1>")[0])
        nav = html.split("<nav")[1].split("</nav>")[0]
        for anchor in ("derivatives", "spaces", "references"):
            self.assertIn(f'href="#{anchor}"', nav)
        self.assertEqual(html.count("<mfrac>"), 2)
        self.assertIn('href="#eq:derivative"', html)
        for symbol in "∂𝔼ℝℚ":
            self.assertIn(symbol, html)

    def test_article_wide_crossrefs(self):
        fixture = (ROOT / "tests/fixtures/crossrefs.md").read_text()
        (self.root / "static/plot.svg").touch()
        for setting in ("", "number-sections: false"):
            with self.subTest(setting=setting):
                self.source.write_text(fixture.replace("number-sections: true", setting)
                                       .replace("@sec:next", "[Second](#sec:next)"))
                self.run_build()
                html = " ".join((self.public / "posts/article/index.html").read_text().split())
                self.assertIn("<nav", html)
                self.assertNotIn("header-section-number", html)
                self.assertNotIn("toc-section-number", html)
                self.assertIn('href="#eq:c">(3)</a>', html)
                self.assertIn("Figure 3.</strong> Last", html)
                self.assertIn("Theorem 3.</strong> Third", html)
                self.assertIn('href="#def:a">1</a>', html)

    def test_section_crossrefs(self):
        shutil.copy(ROOT / "tests/fixtures/crossrefs.md", self.source)
        (self.root / "static/plot.svg").touch()
        self.run_build()
        html = " ".join((self.public / "posts/article/index.html").read_text().split())
        for expected in [
            'class="toc-section-number">2</span> Second',
            'href="#sec:next">2</a>', 'href="#ref-example"',
            'href="#thm:b">1.2</a>', 'href="#def:a">1.1</a>',
            'href="#eq:a">(1.1)</a>, <a href="#eq:b">(1.2)</a>',
            'href="#eq:a">(1.1)</a>–<a href="#eq:c">(2.1)</a>',
            'Theorem 1.1 (First result).', 'Theorem 1.2.', 'Theorem 2.1.',
            'Definition 1.1.', '<em>Proof.</em>', '<strong>Theorem.</strong>',
            'href="#fig:b">1.2</a>', 'Figure 1.1.</strong> First',
            'Figure 1.2.</strong> See figure <a href="#fig:a">1.1</a>',
            'Figure 2.1.</strong> Last', 'width="600"', 'alt="See figure 1.1."',
        ]:
            with self.subTest(expected=expected):
                self.assertIn(expected, html)
        self.assertEqual(html.count('<strong>Figure '), 3)
        self.assertIn('<h2 class="unnumbered" id="references">References</h2>', html)

    def test_bad_markdown(self):
        for body, error in [
            ("", "Empty page"),
            ("<p>Text</p>", "Unexpected raw"),
            ("Text</p>", "Unexpected raw"),
            (r"Legacy \( R_n \)", "Legacy math delimiters"),
            (r"Legacy \[ x \]", "Legacy math delimiters"),
            (r"$\undefinedMacro{x}$", "undefinedMacro"),
            ("[@unknown]", "unknown"),
            ("$$a$$ {#eq:a}\n\n$$b$$ {#eq:b}\n\n@eq:b--@eq:a", "Invalid reference range"),
            ("::: {.lemma #lem:a}\nA\n:::\n\n$$x$$ {#eq:x}\n\n@lem:a--@eq:x", "Invalid reference range"),
            ("See @fig:missing.", "Unknown figure reference"),
            ("::: {.theorem #lem:x}\nText\n:::", "Expected thm:"),
            ("::: {.lemma #lem:x}\nA\n:::\n\n" * 2, "Duplicate lemma label"),
            ("[@example; @eq:x]", "Mixed reference group"),
            ("$$x$$ {#eq:x}\n\n[@eq:x; @example]", "Mixed reference group"),
            ("See @eq:missing.", "Unknown equation reference"),
            ("$$x$$ {#eq:x}\n\n$$y$$ {#eq:x}", "Duplicate equation label"),
        ]:
            with self.subTest(body=body):
                self.source.write_text(HEADER + body)
                self.run_build(error=error)

    def test_missing_title(self):
        self.source.write_text("# Heading\n\nText")
        self.run_build(error="Missing title")

    def test_links_and_catalogue(self):
        self.source.write_text(HEADER + "[bad](#absent) ![img](/missing.svg) [pdf](/lost.pdf)")
        for error in ("missing fragment: #absent", "missing local target: /missing.svg",
                      "missing local target: /lost.pdf"):
            self.run_build(error=error)
        self.source.write_text(HEADER + "Text")
        self.home.write_text(HOME + "[Article](/posts/article#absent)")
        self.run_build(error="missing fragment")
        self.home.write_text(HOME)
        self.run_build()
        self.assertEqual(self.old.read_text().count('href="/posts/article"'), 1)
        # Simulate a dropped catalogue entry after generation.
        self.old.write_text("<p>No posts</p>")
        with self.assertRaisesRegex(ValidationError, "missing from homepage"):
            validate_site(self.public, {Path("index.html"): self.home,
                                        Path("posts/article/index.html"): self.source})

    def test_discovery_and_order(self):
        posts = self.source.parent
        subject = posts / "finance"
        nested = subject / "option-pricing"
        nested.mkdir(parents=True)
        (subject / "_index.md").write_text(
            "---\ntitle: Markets\norder: 1\n---\n\nA *short* introduction to $x$.")
        (posts / "analysis").mkdir()
        (posts / "analysis/result.md").write_text(HEADER + "Body")
        for file, title, extra in [
            ("first", "Zebra", "order: 1\n"),
            ("second", "Beta", "order: 2\n"),
            ("z", "apple", ""),
            ("a", "Cherry", ""),
            ("option-pricing/one", r"Price $\R$", ""),
        ]:
            (subject / (file + ".md")).write_text(f"---\ntitle: {title}\n{extra}---\n\nBody")
        self.run_build()
        html = " ".join(self.old.read_text().split())
        body = html.split("</nav>")[1]
        expected = ["Welcome.", "Markets", "A <em>short</em> introduction",
                    "Zebra", "Beta", "apple", "Cherry", "Option Pricing", "Price", "Analysis"]
        positions = [body.index(text) for text in expected]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('href="/posts/finance/option-pricing/one"', body)
        self.assertIn('href="#option-pricing"', html)
        self.assertIn("ℝ", body)
        self.assertFalse((self.public / "posts/finance/index.html").exists())
        self.assertNotIn("_index", html)

    def test_breadcrumbs_follow_catalogue_anchors(self):
        for subject in ("finance", "physics"):
            folder = self.source.parent / subject / "theory"
            folder.mkdir(parents=True)
            (folder / "example.md").write_text(HEADER + "Body")
        (self.source.parent / "finance/_index.md").write_text(
            "---\ntitle: Markets & finance\n---\n")
        self.run_build()
        for subject, title, anchor in [
            ("finance", "Markets &amp; finance", "theory"),
            ("physics", "Physics", "theory-1"),
        ]:
            page = self.public / "posts" / subject / "theory/example/index.html"
            html = " ".join(page.read_text().split())
            trail = html.split('<nav class="breadcrumbs"')[1].split("</nav>")[0]
            self.assertEqual(trail.count("<a "), 2)
            self.assertIn(f'href="/#{subject}">{title}</a>', trail)
            self.assertIn(f'href="/#{anchor}">Theory</a>', trail)
            self.assertNotIn('id="table-of-contents"', html)
            self.assertIn('href="/#writings"', html)
            self.assertIn('href="#top"', html)

    def test_drafts(self):
        folder = self.source.parent / "unfinished"
        folder.mkdir()
        (folder / "note.md").write_text("---\ndraft: true\n---\n")
        self.source.write_text(HEADER + "[Draft](/posts/unfinished/note)")
        self.run_build(error="missing local target")
        self.source.write_text(HEADER + "Body")
        self.run_build()
        self.assertNotIn("unfinished", self.old.read_text().lower())
        self.assertFalse((self.public / "posts/unfinished").exists())

    def test_catalogue_metadata(self):
        for field, error in [("order: last", "integer order"), ("draft: unsure", "boolean")]:
            self.source.write_text(f"---\ntitle: Article\n{field}\n---\n\nBody")
            self.run_build(error=error)

    def test_check_only(self):
        self.home.write_text(HOME + "[Article](/posts/article/?q=1#article)")
        (self.root / "static/a b.pdf").touch()
        self.source.write_text(HEADER + "[PDF](../../a%20b.pdf#page=2) [Web](https://example.org)")
        self.run_build("--check")

    def test_subject_validation(self):
        topic = self.source.parent / "topic"
        topic.mkdir()
        (topic / "example.md").write_text(HEADER + "Body")
        for body, error in [(r"\(x\)", "Legacy math delimiters"),
                            ("<p>Bad</p>", "Unexpected raw"),
                            ("[Broken](/gone)", "missing local target")]:
            (topic / "_index.md").write_text(body)
            self.run_build(error=error)

    def test_html_checks(self):
        page = Page('<p id="x"></p><div id="x"><span class="math inline">$x$</span></div>')
        self.assertIn("duplicate HTML id: x", page.errors)
        self.assertTrue(any("unconverted TeX" in e for e in page.errors))

    def test_failed_publish_rolls_back(self):
        staging = self.root / ".build-test"
        staging.mkdir()
        with self.assertRaises(OSError):
            publish(staging / "missing", self.public)
        self.assertEqual(self.old.read_text(), "previous build")
