"""Compile a JHEP review PDF and optionally package an author-approved source archive."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

JHEP_HOST = "jhep.sissa.it"
JHEP_STYLE_DIR = "/jhep/help/JHEP/TeXclass/DOCS"
JHEP_DOWNLOADS = f"https://{JHEP_HOST}{JHEP_STYLE_DIR}"
JHEP_STYLE_SHA256 = {
    "jheppub.sty": "478c47bf3d831b723766104b4c506de19f04bf5ede537cc25aeda9f3f5ade2a0",
    "JHEP.bst": "7d94537265ba1185f58d85b052d92bac855a0740ddddbcdbe338621cc4649f4a",
}
REVIEW_FILE = "author-review.json"
SOURCE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*")
SOURCE_TYPES = {".tex", ".bib", ".bst", ".bbl", ".gls", ".sty", ".cls", ".pdf", ".png", ".jpg", ".jpeg", ".ps", ".eps"}
ARXIV_DATE = r"[0-9]{2}(?:0[1-9]|1[0-2])"
ARXIV_ID = re.compile(
    rf"(?:{ARXIV_DATE}\.[0-9]{{4,5}}|[a-z][a-z0-9-]*(?:\.[A-Z]{{2}})?/{ARXIV_DATE}[0-9]{{3}})(?:v[1-9][0-9]*)?"
)
UNRESOLVED = re.compile(
    r"(?:Citation|Reference)\s+[^\n]+\bundefined\b|There were (?:undefined (?:references|citations)|multiply-defined labels)",
    re.IGNORECASE,
)


def missing_style(name):
    return ValueError(
        f"put {name} beside main.tex and list it in {REVIEW_FILE} sources: {JHEP_DOWNLOADS}/{name}"
        "; or list it and use --fetch-styles for a review build"
    )


def fetch_style(target):
    name = target.name
    url = f"{JHEP_DOWNLOADS}/{name}"
    connection = HTTPSConnection(JHEP_HOST, timeout=15)
    try:
        connection.request("GET", f"{JHEP_STYLE_DIR}/{name}")
        with connection.getresponse() as response:
            if response.status != 200:
                raise ValueError(f"could not download {url}: HTTP {response.status}")
            data = response.read(64 * 1024)
    except (OSError, HTTPException) as error:
        raise ValueError(f"could not download {url}: {error}") from error
    finally:
        connection.close()
    if hashlib.sha256(data).hexdigest() != JHEP_STYLE_SHA256[name]:
        raise ValueError(f"download from {url} did not match the pinned SHA-256; review and install {name} manually")
    # Publish the verified file without replacing any paper-local copy.
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".jhep-style-") as directory:
        staged = Path(directory) / name
        staged.write_bytes(data)
        target.hardlink_to(staged)


def load_review(paper, fetch_styles):
    review = json.loads((paper / REVIEW_FILE).read_bytes())
    if not isinstance(review, dict):
        raise ValueError(f"{REVIEW_FILE} must contain a JSON object")
    files = review.get("sources")
    if not isinstance(files, list) or not all(isinstance(name, str) for name in files):
        raise ValueError(f"{REVIEW_FILE} must list source paths in 'sources'")
    if "main.tex" not in files or len(set(files)) != len(files):
        raise ValueError("sources must contain main.tex at the root and list each file only once")
    if "jheppub.sty" not in files:
        raise missing_style("jheppub.sty")
    items = review.get("open_items")
    if not isinstance(items, list) or not all(isinstance(item, str) and item.strip() for item in items):
        raise ValueError(f"{REVIEW_FILE} must list unresolved items in 'open_items'")
    missing_styles = []
    for name in files:
        if not SOURCE_NAME.fullmatch(name) or Path(name).suffix.lower() not in SOURCE_TYPES:
            raise ValueError(f"unsupported source path: {name!r}")
        path = paper / name
        if not path.resolve().is_relative_to(paper):
            raise ValueError(f"source is outside the paper directory: {name!r}")
        if not path.is_file():
            if name not in JHEP_STYLE_SHA256:
                raise ValueError(f"source is missing: {name!r}")
            if not fetch_styles or path.exists() or path.is_symlink():
                raise missing_style(name)
            missing_styles.append(path)
    return review, missing_styles


def require_approval(review):
    if review["open_items"]:
        raise ValueError(f"resolve the open items in {REVIEW_FILE} before archiving")
    arxiv = review.get("arxiv_id")
    if not isinstance(arxiv, str) or not ARXIV_ID.fullmatch(arxiv):
        raise ValueError("record an author-confirmed bare arXiv ID before archiving")
    if review.get("matches_arxiv") is not True or review.get("authors_approved") is not True:
        raise ValueError("author confirmation of version matching and coauthor approval is required before archiving")
    if review.get("ai_disclosure") not in ("methods", "acknowledgments", "not-used"):
        raise ValueError("record the author-confirmed AI disclosure location or not-used before archiving")
    if not review.get("approved_source_sha256"):
        raise ValueError("record the approved review build's source_sha256 as approved_source_sha256 before archiving")


def compile_paper(tectonic, staged, out, bundle):
    command = [tectonic, "--untrusted", "--keep-intermediates", "--keep-logs", "--color", "never", "--outdir", str(out)]
    if bundle is not None:
        command.extend(("--bundle", str(bundle)))
    supplied_bbl = (staged / "main.bbl").is_file()
    with ExitStack() as cleanup:
        if supplied_bbl:
            # Tectonic runs BibTeX on seeing \bibdata, even with a supplied .bbl.
            # Redirect \bibliography for this build only; archive the original main.tex.
            main = staged / "main.tex"
            original = Path(cleanup.enter_context(tempfile.TemporaryDirectory(dir=staged))) / main.name
            main.rename(original)
            cleanup.callback(original.replace, main)
            main.write_text(
                r"\AddToHook{begindocument/end}{\renewcommand{\bibliography}[1]{\input{main.bbl}}}"
                f"\n\\input{{{original.relative_to(staged).as_posix()}}}\n",
                encoding="ascii",
            )
        run = subprocess.run(
            [*command, "main.tex"], cwd=staged, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace", check=False,
        )
    (out / "build.log").write_text(run.stdout, encoding="utf-8")
    if "build may not be reproducible in other environments" in run.stdout:
        print(f"preflight: TeX read an absolute input path; check dependencies in {out / 'build.log'}", file=sys.stderr)
    bibtex_used = False
    for aux in out.rglob("*.aux"):
        text = aux.read_text(encoding="utf-8", errors="replace")
        bibtex_used |= r"\bibdata{" in text
        if not supplied_bbl and r"\bibstyle{JHEP}" in text and not (staged / "JHEP.bst").is_file():
            raise missing_style("JHEP.bst")
    if run.returncode:
        raise ValueError(f"TeX compilation failed; inspect {out / 'build.log'}")
    if "errors were issued by BibTeX" in run.stdout:
        raise ValueError(f"BibTeX reported errors; inspect {out / 'build.log'}")
    log = out / "main.log"
    if UNRESOLVED.search(log.read_text(encoding="utf-8", errors="replace")):
        raise ValueError(f"unresolved citations, references, or duplicate labels; inspect {log}")
    if not (out / "main.pdf").is_file():
        raise ValueError(f"TeX produced no main.pdf; inspect {log}")
    if supplied_bbl and bibtex_used:
        raise ValueError(f"TeX attempted to rebuild the supplied main.bbl; inspect {log}")
    bbl = out / "main.bbl"
    if bibtex_used and (not bbl.is_file() or bbl.stat().st_size == 0):
        raise ValueError(f"BibTeX did not produce a usable main.bbl; inspect {log}")
    return bbl if bibtex_used else None


def source_digest(sources):
    digest = hashlib.sha256()
    for name, path in sorted(sources.items()):
        file_digest = hashlib.sha256()
        with path.open("rb") as stream:
            while block := stream.read(1024 * 1024):
                file_digest.update(block)
        digest.update(name.encode("ascii") + b"\0" + file_digest.digest())
    return digest.hexdigest()


def preflight(paper, out, archive, bundle, fetch_tex, fetch_styles):
    review, missing_styles = load_review(paper, fetch_styles)
    if archive:
        require_approval(review)
    if bundle is None:
        if not fetch_tex:
            raise ValueError("supply a local Tectonic bundle with --bundle PATH, or authorize TeX downloads with --fetch-tex")
    else:
        bundle = bundle.resolve(strict=True)
    tectonic = shutil.which("tectonic")
    if tectonic is None:
        raise ValueError("install Tectonic and put it on PATH: https://tectonic-typesetting.github.io/book/latest/installation/")
    out.mkdir()
    for target in missing_styles:
        fetch_style(target)
    with tempfile.TemporaryDirectory(prefix="jhep-sources-") as directory:
        staged = Path(directory)
        sources = {name: staged / name for name in review["sources"]}
        for name, target in sources.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(paper / name, target)
        bbl = compile_paper(tectonic, staged, out, bundle)
        if bbl is not None:
            sources["main.bbl"] = bbl
        digest = source_digest(sources)
        if archive and review["approved_source_sha256"] != digest:
            raise ValueError("archive sources differ from the approved review build; obtain fresh author approval")
        result = {"pdf": str(out / "main.pdf"), "open_items": len(review["open_items"]), "source_sha256": digest}
        if archive:
            zip_path = out / "jhep-source.zip"
            with ZipFile(zip_path, "x", ZIP_DEFLATED) as package:
                for name, path in sources.items():
                    package.write(path, name)
            result["archive"] = str(zip_path)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path, help="Directory containing main.tex, its JHEP styles, and author-review.json")
    parser.add_argument("--out", type=Path, required=True, help="New build directory; parent must exist")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--archive", action="store_true", help="Also make a source archive after author confirmation")
    mode.add_argument("--fetch-styles", action="store_true", help="Fetch missing, listed official JHEP styles for a review build")
    tex = parser.add_mutually_exclusive_group()
    tex.add_argument("--bundle", type=Path, help="Local Tectonic resource bundle for an offline TeX build")
    tex.add_argument("--fetch-tex", action="store_true", help="Allow network access for Tectonic resources")
    args = parser.parse_args()
    try:
        result = preflight(
            args.paper.resolve(), args.out.resolve(), args.archive, args.bundle, args.fetch_tex, args.fetch_styles,
        )
    except (ValueError, OSError) as error:
        print(f"preflight: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
