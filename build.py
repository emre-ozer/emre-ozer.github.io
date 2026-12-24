"""Build the site in a staging directory and publish only validated output."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from validate import ValidationError, validate_site

ROOT = Path(__file__).resolve().parent


def render(source, destination, *, home):
    destination.parent.mkdir(parents=True, exist_ok=True)
    template = "home.html" if home else "post.html"
    options = [
        "pandoc", "math/macros.tex", str(source), "--from=markdown+latex_macros", "--to=html5", "--mathml",
        "--toc", "--fail-if-warnings", f"--template=templates/{template}",
        "--lua-filter=filters/validate.lua",
        "--lua-filter=filters/external-links.lua",
        "--lua-filter=filters/crossrefs.lua",
        "--variable=site_base:", f"--output={destination}",
    ]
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


def build(output):
    shutil.copytree(ROOT / "static", output, ignore=shutil.ignore_patterns(".DS_Store"))
    pages = {}
    for source in sorted((ROOT / "content").rglob("*.md")):
        path = source.relative_to(ROOT / "content")
        home = path == Path("index.md")
        if not home and path.parts[0] != "posts":
            raise ValidationError(f"Unexpected Markdown file: content/{path}")
        target = Path("index.html") if home else path.with_suffix("") / "index.html"
        if (output / target).exists():
            raise ValidationError(f"content/{path}: output collision at {target}")
        pages[target] = source.relative_to(ROOT)
        render(pages[target], output / target, home=home)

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
