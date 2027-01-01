"""Optional production checks for the released PDF and the two Tectonic runs.

Requires Poppler's pdffonts, pymupdf and pypdf. Run from any directory.
Pass --compare DIR for a byte comparison against a fresh clean build.
This script checks typesetting and transcription only.
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pymupdf
import pypdf


def check(compare):
    if not __debug__:
        raise RuntimeError("Run the PDF checks with assertions enabled")
    paper = Path(__file__).resolve().parent
    root = paper.parent
    evidence = root / "evidence"
    pdf = paper / "main.pdf"
    tex = (paper / "main.tex").read_text(encoding="utf-8")
    all_logs = [evidence / "main.log", evidence / "tectonic.log", evidence / "tectonic-rebuild.log"]
    if compare:
        all_logs.append(compare / "main.log")
    issues = r"(?i)warning:|overfull|underfull|missing character|undefined|multiply[ -]defined|^!|^error:"
    for filename in all_logs:
        rows = filename.read_text(encoding="utf-8").splitlines()
        assert rows, f"empty log {filename}"
        offenders = [line for line in rows if re.search(issues, line)]
        assert not offenders, (filename, offenders)
    print("PASS  Tectonic and LaTeX logs, no warnings, errors or bad boxes")
    for file in (paper / "main.tex", pdf, evidence / "main.log"):
        content = file.read_bytes()
        if compare:
            assert content == (compare / file.name).read_bytes(), f"build mismatch for {file.name}"
            print(
                "PASS  Clean builds match",
                file.name,
                len(content),
                "bytes",
                hashlib.sha256(content).hexdigest(),
            )

    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    refs = [
        label
        for group in re.findall(r"\\(?:[cC]|eq)?ref\{(.*?)\}", tex)
        for label in group.split(",")
    ]
    assert len(labels) == len(set(labels)) and not set(refs).difference(labels)
    bib = re.findall(r"\\bibitem\{([^}]+)\}", tex)
    citations = [
        entry
        for group in re.findall(r"\\cite(?:\[[^\]]+\])?\{([^}]*)\}", tex)
        for entry in group.split(",")
    ]
    assert len(bib) == len(set(bib)) == 11 and set(bib) == set(citations)
    print(
        f"PASS  {len(labels)} distinct labels, {len(refs)} reference targets, {len(bib)} cited bibliography entries"
    )
    f = pymupdf.open(pdf)
    g = pypdf.PdfReader(pdf, strict=True)
    assert len(g.pages) == len(f) == 34 and all(
        p.rect.width == 612 and p.rect.height == 792 for p in f
    )
    assert f.metadata["author"] == g.metadata.author == "Taylor Leach"
    assert (
        f.metadata["title"]
        == "Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons"
    )
    assert "20261231" in f.metadata["creationDate"]
    texts = [p.get_text() for p in f]
    assert all(len(s) > 600 for s in texts)
    text = "\n".join(texts)
    assert not any(key in text for key in ("\u2014", "\ufffd", "??", "[?]", "DRAFT", "undefined"))
    assert all(
        s in texts[0]
        for s in (
            "Taylor Leach",
            "Independent Researcher",
            "tee@bhfmgmt.com",
            "December 31, 2026",
            "81V55",
            "81Q10",
            "35P15",
            "65G20",
        )
    )
    assert all(
        s in texts[-1] for s in ("References", "GPT-6.3 Astra", "Claude Fable 5.2", "Gemini 4 Neon")
    )
    assert all(s in text for s in ("(A5)", "14 336", "1 606 528", "0.847152"))
    print(
        f"PASS  {len(f)} nonblank letter-size pages, title, author, affiliation, contact, date, MSC, AI disclosure"
    )
    toc = f.get_toc()
    assert all(0 < p <= len(f) for _, _, p in toc)
    assert len(toc) >= 55 and toc[-1][1] == "References"
    links = [link for p in f for link in p.get_links()]
    external = {link["uri"] for link in links if link["kind"] == pymupdf.LINK_URI}
    inside = [link for link in links if link["kind"] != pymupdf.LINK_URI]
    assert all(0 <= link["page"] < len(f) for link in inside)
    assert all(u.startswith(("https://", "mailto:")) for u in external)
    dois = {u for u in external if u.startswith("https://doi.org/")}
    arxiv = {u for u in external if u.startswith("https://arxiv.org/abs/")}
    assert len(dois) == 9 and len(arxiv) == 4
    assert "https://math.caltech.edu/SimonPapers/R62.pdf" in external
    assert not any("electronicsandbooks" in u for u in external)
    print(
        "PASS ",
        len(toc),
        "bookmarks,",
        len(inside),
        "internal links with valid targets,",
        len(external),
        "distinct external targets including 9 DOIs and 4 arXiv IDs",
    )
    assert tex.count(r"\begin{tikzpicture}") == 2 and not any(p.get_images() for p in f)
    assert all(
        len(f[i].get_drawings()) > 17 and "Figure " + str(n) + "." in texts[i]
        for n, i in ((1, 2), (2, 11))
    )
    assert [int(m) for m in re.findall(r"^Table ([1-7])\.", text, flags=re.MULTILINE)] == list(
        range(1, 8)
    )
    fonts = subprocess.run(
        ["pdffonts", str(pdf)], check=True, capture_output=True, text=True
    ).stdout.splitlines()[2:]
    assert all(s.split()[-5:-3] == ["yes", "yes"] for s in fonts)
    assert all("Type 3 " not in s for s in fonts)
    print(
        "PASS ",
        len(fonts),
        "embedded font subsets, no Type 3 fonts, two vector figures, no raster images, seven numbered tables",
    )
    numbers = re.sub(r"\s+", "", text).replace("\u2212", "-")
    for label in ("I9", "Int3"):
        cert = json.loads((root / f"verifiers/arb/data/cert_{label}.json").read_bytes())
        for key, val in cert["summary"].items():
            if isinstance(val, int):
                assert str(val) in numbers, (label, key, val)
        for k, v in cert["summary"]["reserves"].items():
            if k != "single_coefficient":
                assert str(v) in numbers, (label, k, v)
        for k, v in cert["rounded_display"].items():
            assert v in numbers, (label, k, v)
    print(
        "PASS  Signed energy numerators, reserve numerators and displayed values extracted from PDF"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare", type=Path, help="directory with main.tex, main.pdf and main.log"
    )
    check(parser.parse_args().compare)
