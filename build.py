"""Build the site in a staging directory and publish only validated output."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote

from validate import ValidationError, validate_site

ROOT = Path(__file__).resolve().parent


def render(source, destination, *, home=False, breadcrumbs=None):
    destination.parent.mkdir(parents=True, exist_ok=True)
    template = "home.html" if home else "post.html"
    options = [
        "pandoc", "math/macros.tex", str(source), "--from=markdown+latex_macros", "--to=html5", "--mathml",
        "--toc", "--fail-if-warnings", f"--template=templates/{template}",
        "--lua-filter=filters/validate.lua",
        *(["--lua-filter=filters/catalogue.lua"] if home else []),
        "--lua-filter=filters/external-links.lua",
        "--lua-filter=filters/crossrefs.lua",
        "--variable=site_base:", f"--output={destination}",
    ]
    if breadcrumbs:
        options.append("--variable-json=breadcrumbs:" + json.dumps(breadcrumbs))
    if not home:
        options.extend([
            "--number-sections", "--bibliography=references.bib", "--metadata=link-citations:true",
            "--citeproc", "--lua-filter=filters/post.lua",
        ])

    try:
        subprocess.run(options, cwd=ROOT, check=True)
    except subprocess.CalledProcessError as exc:
        raise ValidationError(f"{source}: Pandoc failed (exit {exc.returncode})") from exc

    # Keep fractions in aligned equations at display size.
    html = destination.read_text(encoding="utf-8")
    html = html.replace("<mtable>", '<mtable displaystyle="true">')
    destination.write_text(html, encoding="utf-8")


def discover():
    """Group Markdown sources by directory, keeping paths relative to the site."""
    root = Path("posts")
    articles = []
    folders = {root: {"articles": [], "children": []}}
    for source in sorted((ROOT / "content").rglob("*.md")):
        path = source.relative_to(ROOT / "content")
        if path == Path("index.md"):
            continue
        if path.parts[0] != "posts" or path == root / "_index.md":
            raise ValidationError(f"Unexpected Markdown file: content/{path}")
        parent = root
        for part in path.parts[1:-1]:
            child = parent / part
            if child not in folders:
                folders[child] = {
                    "slug": part, "fallback": part.replace("-", " ").title(),
                    "articles": [], "children": [],
                }
                folders[parent]["children"].append(folders[child])
            parent = child
        if path.name == "_index.md":
            folders[parent]["source"] = f"content/{path}"
        else:
            articles.append(Path("content") / path)
            folders[parent]["articles"].append({
                "source": f"content/{path}", "url": "/" + quote(path.with_suffix("").as_posix()),
            })
    return folders[root], articles


def build(output):
    shutil.copytree(ROOT / "static", output, ignore=shutil.ignore_patterns(".DS_Store"))
    pages = {}

    def add_page(source, target, *, home=False, breadcrumbs=None):
        if (output / target).exists():
            raise ValidationError(f"{source}: output collision at {target}")
        pages[target] = source
        render(source, output / target, home=home, breadcrumbs=breadcrumbs)

    # Keep the list of sources independent of generated links for validate_site.
    tree, articles = discover()
    (output.parent / "catalogue.json").write_text(json.dumps(tree), encoding="utf-8")
    add_page(Path("content/index.md"), Path("index.html"), home=True)
    navigation = json.loads((output.parent / "navigation.json").read_text(encoding="utf-8"))
    drafts = set(navigation["drafts"])
    for source in articles:
        if str(source) in drafts:
            continue
        target = source.relative_to("content").with_suffix("") / "index.html"
        add_page(source, target, breadcrumbs=navigation["breadcrumbs"][str(source)])

    validate_site(output, pages)
    print(f"Validated {len(pages)} pages.")


def publish(output, public):
    # Staging and public are on the same filesystem. Retain a rollback copy
    # until the second rename succeeds.
    # Keep the backup outside TemporaryDirectory so even a failed rollback
    # cannot cause cleanup to delete the last good site.
    previous = output.parent.with_name(output.parent.name + "-previous")
    if previous.exists() or previous.is_symlink():
        raise ValidationError(f"Backup path already exists: {previous}")
    if public.is_symlink() or (public.exists() and not public.is_dir()):
        raise ValidationError(f"Expected a regular directory: {public}")
    if public.exists():
        public.rename(previous)
    try:
        output.rename(public)
    except BaseException:
        if previous.exists():
            previous.rename(public)
        raise
    if previous.exists():
        shutil.rmtree(previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without replacing public/")
    args = parser.parse_args()
    try:
        with TemporaryDirectory(dir=ROOT, prefix=".build-") as temp:
            output = Path(temp) / "site"
            build(output)
            if not args.check:
                publish(output, ROOT / "public")
    except (ValidationError, OSError) as exc:
        parser.exit(1, f"Build failed: {exc}\n")


if __name__ == "__main__":
    main()
