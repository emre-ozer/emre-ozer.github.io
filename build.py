from pathlib import Path
import subprocess
import shutil

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
PUBLIC = ROOT / "public"
SITE_BASE = ""

MD_TYPE_HOME = "HOME"
MD_TYPE_POST = "POST"


def resolve_md_type(source: Path) -> str:
    relative = source.relative_to(CONTENT)
    if relative == Path("index.md"):
        return MD_TYPE_HOME
    elif relative.parts[0] == "posts":
        return MD_TYPE_POST
    raise ValueError(f"{source} type could not be resolved.")


def get_html_template(source: Path) -> Path:
    md_type = resolve_md_type(source)
    if md_type == MD_TYPE_HOME:
        return ROOT / "templates/home.html"
    elif md_type == MD_TYPE_POST:
        return ROOT / "templates/post.html"
    raise ValueError


def output_path(source: Path) -> Path:
    md_type = resolve_md_type(source)
    # pages/index.md -> public/index.html
    if md_type == MD_TYPE_HOME:
        return PUBLIC / "index.html"
    # posts/foo.md  -> public/posts/foo/index.html
    elif md_type == MD_TYPE_POST:
        return PUBLIC / source.relative_to(CONTENT).with_suffix("") / "index.html"
    raise ValueError


def build_page(source: Path) -> None:
    md_type = resolve_md_type(source)
    if md_type == MD_TYPE_HOME:
        build_page_home(source)
    elif md_type == MD_TYPE_POST:
        build_page_post(source)
    else:
        raise ValueError


def build_page_home(source: Path) -> None:
    destination = output_path(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    template = get_html_template(source)
    subprocess.run([
        "pandoc",
        str(source),
        "--from=markdown",
        "--to=html5",
        "--mathml",
        "--toc",
        f"--template={template}",
        "--lua-filter=filters/external-links.lua",
        f"--variable=site_base:{SITE_BASE}",
        f"--output={destination}",
    ], check=True)
    print(f"{source} -> {destination}")


def build_page_post(source: Path) -> None:
    destination = output_path(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    template = get_html_template(source)
    subprocess.run([
        "pandoc",
        str(source),
        "--from=markdown",
        "--to=html5",
        "--mathml",
        f"--template={template}",
        "--lua-filter=filters/external-links.lua",
        "--lua-filter=filters/equations.lua",
        f"--variable=site_base:{SITE_BASE}",
        f"--output={destination}",
        f"--bibliography={ROOT/'references.bib'}",
        "--citeproc",
    ], check=True)
    print(f"{source} -> {destination}")
    post_process_page(destination)


def post_process_page(source: Path) -> None:
    html = source.read_text(encoding="utf-8")
    html = html.replace("<mtable>", "<mtable displaystyle=\"true\">")
    source.write_text(html)


def main():
    # start with clean output dir
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir()
    # copy statics
    for source in STATIC.rglob("*"):
        if source.is_file():
            destination = PUBLIC / source.relative_to(STATIC)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
    # build pages
    for source in CONTENT.rglob("*.md"):
        build_page(source)


if __name__ == "__main__":
    main()
