import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SKILL = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL / "assets" / "template"
SCRIPT = SKILL / "scripts" / "preflight.py"


def invoke_preflight(paper, out, *flags, timeout=30):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(paper), "--out", str(out), *flags],
        cwd=out.parent, capture_output=True, text=True, timeout=timeout,
    )


class JhepPreflightTest(unittest.TestCase):
    options = None

    @classmethod
    def setUpClass(cls):
        if cls.options is None:
            raise RuntimeError("Run python3 tests/test_preflight.py with --fetch or --styles DIR --bundle PATH.")
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        paper = cls.fixture = Path(directory.name) / "paper"
        shutil.copytree(TEMPLATE, paper)

        # Exercise BibTeX and nested includes with test inputs, not a worked manuscript.
        main = paper / "main.tex"
        fixture = "\n".join((
            r"See figure~\ref{fig:box} and ref.~\cite{fixture}.",
            r"\begin{figure}\input{figures/box.tex}\caption{Test figure}\label{fig:box}\end{figure}",
            r"\bibliographystyle{JHEP}",
            r"\bibliography{references}",
            r"\end{document}",
        ))
        main.write_text(main.read_text(encoding="utf-8").replace(r"\end{document}", fixture), encoding="utf-8")
        figure = paper / "figures" / "box.tex"
        figure.parent.mkdir()
        figure.write_text(r"\rule{1cm}{1cm}", encoding="utf-8")
        (paper / "references.bib").write_text(
            "@misc{fixture, author={A. Author}, title={Test input}, year={2000}}\n", encoding="utf-8",
        )
        review_path = paper / "author-review.json"
        review = json.loads(review_path.read_bytes())
        review["sources"].extend(["JHEP.bst", "references.bib", "figures/box.tex"])
        review_path.write_text(json.dumps(review), encoding="utf-8")

        cls.bundle_args = ("--bundle", str(cls.options.bundle.resolve())) if cls.options.bundle else ()
        cls.tex_args = cls.bundle_args or ("--fetch-tex",)

        if cls.options.styles is not None:
            for name in ("jheppub.sty", "JHEP.bst"):
                shutil.copyfile(cls.options.styles / name, paper / name)
            return

        build = paper.with_name("bootstrap")
        result = invoke_preflight(paper, build, "--fetch-styles", "--fetch-tex", timeout=120)
        if result.returncode:
            log = build / "build.log"
            detail = log.read_text(encoding="utf-8") if log.is_file() else ""
            raise RuntimeError(f"could not prepare JHEP dependencies:\n{result.stderr}{detail}".rstrip())

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        self.paper = self.work / "paper"
        self.out = self.work / "build"
        shutil.copytree(self.fixture, self.paper)

    def run_preflight(self, *flags, paper=None):
        return invoke_preflight(paper or self.paper, self.out, *self.tex_args, *flags)

    def confirm_for_archive_test(self, arxiv_id="9901.99999v1"):
        build = invoke_preflight(self.paper, self.work / "review", *self.tex_args)
        self.assertEqual(build.returncode, 0, build.stderr)
        path = self.paper / "author-review.json"
        review = json.loads(path.read_bytes())
        # Synthetic attestations apply only to the temporary test paper.
        review.update(open_items=[], arxiv_id=arxiv_id, matches_arxiv=True, authors_approved=True, ai_disclosure="not-used")
        review["approved_source_sha256"] = json.loads(build.stdout)["source_sha256"]
        path.write_text(json.dumps(review), encoding="utf-8")

    def test_compact_starter_compiles(self):
        starter = self.work / "starter"
        shutil.copytree(TEMPLATE, starter)
        shutil.copyfile(self.paper / "jheppub.sty", starter / "jheppub.sty")
        result = self.run_preflight(paper=starter)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.out / "main.pdf").read_bytes().startswith(b"%PDF-"))
        self.assertEqual(json.loads(result.stdout)["open_items"], 1)
        self.assertFalse((self.out / "main.bbl").exists())

    def test_review_build_includes_bibliography_but_no_archive(self):
        result = self.run_preflight()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.out / "main.pdf").read_bytes().startswith(b"%PDF-"))
        self.assertIn(b"{fixture}", (self.out / "main.bbl").read_bytes())
        self.assertFalse((self.out / "jhep-source.zip").exists())

    def test_missing_local_styles_point_to_official_downloads(self):
        for name in ("jheppub.sty", "JHEP.bst"):
            with self.subTest(style=name):
                style = self.paper / name
                saved = style.rename(self.work / name)
                try:
                    result = self.run_preflight()
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(f"put {name} beside main.tex", result.stderr)
                    self.assertIn(f"https://jhep.sissa.it/jhep/help/JHEP/TeXclass/DOCS/{name}", result.stderr)
                    self.assertIn("--fetch-styles", result.stderr)
                    self.assertFalse(self.out.exists())
                finally:
                    saved.rename(style)

    def test_fetch_styles_keeps_a_paper_local_copy(self):
        style = self.paper / "jheppub.sty"
        original = b"% Paper-local copy\n" + style.read_bytes()
        style.write_bytes(original)
        result = self.run_preflight("--fetch-styles")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.out / "main.pdf").is_file())
        self.assertEqual(style.read_bytes(), original)

    def test_archive_cannot_fetch_a_missing_style(self):
        style = self.paper / "jheppub.sty"
        style.unlink()
        result = self.run_preflight("--archive", "--fetch-styles")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--fetch-styles: not allowed with argument --archive", result.stderr)
        self.assertFalse(style.exists())
        self.assertFalse(self.out.exists())

    def test_bibtex_cannot_use_an_unlisted_jhep_style(self):
        path = self.paper / "author-review.json"
        review = json.loads(path.read_bytes())
        review["sources"].remove("JHEP.bst")
        path.write_text(json.dumps(review), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("list it in author-review.json sources", result.stderr)
        self.assertIn("DOCS/JHEP.bst", result.stderr)

    def test_open_items_block_submission_archive(self):
        result = self.run_preflight("--archive")
        self.assertEqual(result.returncode, 2)
        self.assertIn("resolve the open items", result.stderr)
        self.assertFalse(self.out.exists())

    def test_clearing_open_items_does_not_replace_author_confirmation(self):
        path = self.paper / "author-review.json"
        self.confirm_for_archive_test()
        confirmed = json.loads(path.read_bytes())
        for key, value, message in (
            ("arxiv_id", None, "author-confirmed bare arXiv ID"),
            ("arxiv_id", "2413.00001", "author-confirmed bare arXiv ID"),
            ("authors_approved", False, "coauthor approval"),
            ("ai_disclosure", None, "AI disclosure location"),
            ("approved_source_sha256", None, "approved_source_sha256"),
        ):
            with self.subTest(key=key):
                path.write_text(json.dumps(dict(confirmed, **{key: value})), encoding="utf-8")
                result = self.run_preflight("--archive")
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.out.exists())

    def test_archive_contains_the_compiled_sources_and_bbl_only(self):
        self.confirm_for_archive_test()
        (self.paper / "unrelated.tex").write_text("Not a compilation input", encoding="utf-8")
        result = self.run_preflight("--archive")
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(self.out / "jhep-source.zip") as package:
            self.assertEqual(set(package.namelist()), {
                "main.tex", "main.bbl", "references.bib", "figures/box.tex", "jheppub.sty", "JHEP.bst",
            })
            self.assertEqual(package.read("main.bbl"), (self.out / "main.bbl").read_bytes())
            for name in ("jheppub.sty", "JHEP.bst"):
                self.assertEqual(package.read(name), (self.paper / name).read_bytes())
            extracted = self.work / "extracted"
            package.extractall(extracted)
        rebuild = self.work / "rebuild"
        rebuild.mkdir()
        result = subprocess.run(
            ["tectonic", "--untrusted", *self.bundle_args, "--outdir", str(rebuild), "main.tex"],
            cwd=extracted, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((rebuild / "main.pdf").read_bytes().startswith(b"%PDF-"))

    def test_archive_accepts_supplied_bibliography_and_glossary(self):
        main = self.paper / "main.tex"
        manuscript = main.read_text(encoding="utf-8").replace(r"\end{document}", "\\input{main.gls}\n\\end{document}")
        main.write_text(manuscript, encoding="utf-8")
        bbl = b"\\begin{thebibliography}{1}\n\\bibitem{fixture} A. Author, Test input (2000).\n\\end{thebibliography}\n"
        glossary = b"\\par Glossary: test entry.\n"
        (self.paper / "main.bbl").write_bytes(bbl)
        (self.paper / "main.gls").write_bytes(glossary)
        path = self.paper / "author-review.json"
        review = json.loads(path.read_bytes())
        review["sources"] = ["main.tex", "jheppub.sty", "figures/box.tex", "main.bbl", "main.gls"]
        path.write_text(json.dumps(review), encoding="utf-8")

        self.confirm_for_archive_test(arxiv_id="math.DG/0211159v1")
        result = self.run_preflight("--archive")
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(self.out / "jhep-source.zip") as package:
            self.assertCountEqual(package.namelist(), review["sources"])
            self.assertEqual(package.read("main.tex"), manuscript.encode())
            self.assertEqual(package.read("main.bbl"), bbl)
            self.assertEqual(package.read("main.gls"), glossary)

    def test_archive_rejects_changed_figure_or_bibliography(self):
        self.confirm_for_archive_test()
        for index, name in enumerate(("figures/box.tex", "references.bib")):
            with self.subTest(name=name):
                source = self.paper / name
                original = source.read_bytes()
                source.write_bytes(original + b"\n% changed after review\n")
                out = self.work / f"archive-{index}"
                try:
                    result = invoke_preflight(self.paper, out, *self.tex_args, "--archive")
                finally:
                    source.write_bytes(original)
                self.assertEqual(result.returncode, 2)
                self.assertIn("archive sources differ from the approved review build", result.stderr)
                self.assertFalse((out / "jhep-source.zip").exists())

    def test_offline_build_requires_a_local_bundle(self):
        result = invoke_preflight(self.paper, self.out)
        self.assertEqual(result.returncode, 2)
        self.assertIn("supply a local Tectonic bundle", result.stderr)
        self.assertFalse(self.out.exists())

    def test_external_input_warns_without_blocking_review(self):
        shared = self.work / "notation.tex"
        shared.write_text("Shared notation.", encoding="utf-8")
        main = self.paper / "main.tex"
        extra = f"\\input{{{shared}}}\n\\end{{document}}"
        main.write_text(main.read_text(encoding="utf-8").replace(r"\end{document}", extra), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TeX read an absolute input path", result.stderr)
        self.assertIn(str(shared), (self.out / "build.log").read_text(encoding="utf-8"))

    def test_bibtex_error_fails_even_when_it_produces_a_bibliography(self):
        main = self.paper / "main.tex"
        manuscript = main.read_text(encoding="utf-8")
        main.write_text(manuscript.replace(r"\bibliography{references}", r"\bibliography{references,absent}"), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("BibTeX reported errors", result.stderr)
        self.assertIn(b"{fixture}", (self.out / "main.bbl").read_bytes())

    def test_missing_bibliography_entry_fails_preflight(self):
        main = self.paper / "main.tex"
        main.write_text(main.read_text().replace(r"\cite{fixture}", r"\cite{unknown-source}"), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("unresolved citations", result.stderr)
        self.assertIn("unknown-source", (self.out / "main.log").read_text())

    def test_missing_label_fails_preflight(self):
        main = self.paper / "main.tex"
        main.write_text(main.read_text().replace(r"\ref{fig:box}", r"\ref{fig:absent}"), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("fig:absent", (self.out / "main.log").read_text())

    def test_missing_figure_input_fails_preflight(self):
        main = self.paper / "main.tex"
        main.write_text(main.read_text().replace("figures/box.tex", "figures/absent.tex"), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("absent.tex", (self.out / "build.log").read_text())

    def test_source_allowlist_cannot_read_outside_paper(self):
        outside = self.work / "outside.tex"
        outside.write_text("Private notes", encoding="utf-8")
        (self.paper / "appendix.tex").symlink_to(outside)
        path = self.paper / "author-review.json"
        review = json.loads(path.read_bytes())
        review["sources"].append("appendix.tex")
        path.write_text(json.dumps(review), encoding="utf-8")
        result = self.run_preflight()
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the paper directory", result.stderr)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify JHEP preflight without modifying the checkout.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fetch", action="store_true", help="Fetch official styles and missing Tectonic resources")
    mode.add_argument("--styles", type=Path, metavar="DIR", help="Use official style files from DIR and compile offline")
    parser.add_argument("--bundle", type=Path, help="Local Tectonic resource bundle; required with --styles")
    options = parser.parse_args()
    if (options.styles is None) != (options.bundle is None):
        parser.error("--styles and --bundle must be used together")
    JhepPreflightTest.options = options
    unittest.main(argv=[sys.argv[0]], verbosity=2)
