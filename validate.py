"""Offline checks for the generated site, including cross-page fragments."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

HOME = Path("index.html")


class ValidationError(Exception):
    pass


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = set()
        self.links = []
        self.errors = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        identifier = attrs.get("id")
        if identifier:
            if identifier in self.ids:
                self.errors.append(f"duplicate HTML id: {identifier}")
            self.ids.add(identifier)
        classes = (attrs.get("class") or "").split()
        if tag == "span" and "math" in classes:
            self.errors.append("unconverted TeX in HTML (expected MathML)")
        for key in ("href", "src"):
            if key in attrs:
                self.links.append((tag, attrs[key] or ""))
        if tag == "img" and "src" not in attrs:
            self.errors.append("image missing src")


def validate_site(root, sources):
    if HOME not in sources:
        raise ValidationError("Missing content/index.md")
    pages = {p.relative_to(root): Page(p.read_text(encoding="utf-8"))
             for p in root.rglob("*.html")}
    catalogue = set()
    errors = []
    for path, page in pages.items():
        # Resolve relative URLs as a browser would for /posts/name/.
        base = "/" + path.as_posix()
        if path.name == "index.html":
            base = base.removesuffix("index.html")
        for tag, link in page.links:
            if not link.strip():
                page.errors.append(f"empty link on <{tag}>")
                continue
            url = urlsplit(urljoin(base, link))
            if url.scheme or url.netloc:
                continue
            target = Path(unquote(url.path).lstrip("/"))
            if ".." in target.parts:
                page.errors.append(f"invalid path: {link}")
                continue
            if (root / target).is_dir():
                target /= "index.html"
            if not (root / target).is_file():
                page.errors.append(f"missing local target: {link}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                page.errors.append(f"missing fragment: {link}")
            if path == HOME and tag == "a":
                catalogue.add(target)
        errors.extend(f"{sources.get(path, path)}: {msg}" for msg in page.errors)

    for post in sorted(set(sources) - catalogue - {HOME}):
        errors.append(f"{sources[post]}: missing from homepage catalogue")
    if errors:
        raise ValidationError("\n".join(errors))
