"""Rebuild CHANGELOG.md from the changelogs inside the Arcodiant.Empyrean.* packages on nuget.org.

    python .github/scripts/sync_changelog.py .   # rewrite CHANGELOG.md and changelog/ under this folder
    python .github/scripts/sync_changelog.py --self-test

Each package ships its own consumer changelog (docs/CHANGELOG.md plus archives under
docs/changelog/). This takes the latest stable version of every package, merges their
release sections and groups them by version, newest first, splitting older eras into
changelog/ so each file stays small enough for GitHub to render. Standard library only.
"""
from __future__ import annotations

import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

PREFIX = "Arcodiant.Empyrean"
CORE = PREFIX
VERSION = re.compile(r"^\d+\.\d+(\.\d+)?$")
SECTION = re.compile(r"^## (.+?)\s*$", re.MULTILINE)
LIMIT = 400_000  # GitHub stops rendering markdown at 512 KB
RELATIVE_LINK = re.compile(r"\[([^\]]+)\]\((?!https?://)[^)]*\)")
HEADER = f"""# Empyrean changelog

What changed for consumers in each release of the `{PREFIX}.*` packages, newest first,
grouped by package. A package with no consumer-facing change in a release is not listed
under it. Read the entries for every version between yours and the one you upgrade to.

This file is generated from the `docs/CHANGELOG.md` shipped inside each package on
nuget.org; do not edit it by hand. Links to package docs are reduced to their text: the
docs are in the package, under `docs/`.
"""


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "empyrean-issues-changelog-sync"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def resource(index: dict, kind: str) -> str:
    return next(r["@id"] for r in index["resources"] if r["@type"].startswith(kind))


def published() -> dict[str, bytes]:
    """{package id: nupkg bytes} for the latest stable version of every package."""
    index = json.loads(get("https://api.nuget.org/v3/index.json"))
    search, flat = resource(index, "SearchQueryService"), resource(index, "PackageBaseAddress/3.0.0")
    hits = json.loads(get(f"{search}?q={PREFIX}&take=200&prerelease=false"))["data"]
    ids = sorted(h["id"] for h in hits if h["id"] == CORE or h["id"].startswith(CORE + "."))
    if CORE not in ids:
        raise SystemExit(f"search found no {CORE}; refusing to write an empty changelog")
    out = {}
    for pid in ids:
        low = pid.lower()
        versions = [v for v in json.loads(get(f"{flat}{low}/index.json"))["versions"] if "-" not in v]
        out[pid] = get(f"{flat}{low}/{versions[-1]}/{low}.{versions[-1]}.nupkg")
    return out


def changelog_files(nupkg: bytes) -> list[str]:
    with zipfile.ZipFile(io.BytesIO(nupkg)) as z:
        names = [n for n in z.namelist()
                 if n == "docs/CHANGELOG.md" or re.fullmatch(r"docs/changelog/[^/]+\.md", n)]
        return [z.read(n).decode("utf-8-sig") for n in names]


def sections(text: str) -> dict[str, str]:
    """{version: entry text} for every version heading in one changelog file."""
    out = {}
    heads = list(SECTION.finditer(text))
    for i, m in enumerate(heads):
        if VERSION.match(m.group(1)):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            out[m.group(1)] = text[m.end():end].strip()
    return out


def tidy(body: str) -> str:
    """Strip package-relative links and push sub-headings below the package heading."""
    lines, fenced = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            line = RELATIVE_LINK.sub(r"\1", line)
            if re.match(r"#{3,5} ", line):
                line = "#" + line
        lines.append(line.rstrip())
    return "\n".join(lines)


def era(version: str) -> str:
    return ".".join(version.split(".")[:2])


def combine(per_package: dict[str, list[str]]) -> list[tuple[str, str]]:
    """[(version, its markdown)], newest first."""
    by_version: dict[str, dict[str, str]] = {}
    for pid, files in per_package.items():
        for text in files:
            for version, body in sections(text).items():
                if body:
                    by_version.setdefault(version, {})[pid] = tidy(body)
    out = []
    for version in sorted(by_version, key=lambda v: tuple(int(x) for x in v.split(".")), reverse=True):
        parts = [f"## {version}\n"]
        for pid in sorted(by_version[version], key=lambda p: (p != CORE, p)):
            parts.append(f"### {pid}\n\n{by_version[version][pid]}\n")
        out.append((version, "\n".join(parts)))
    return out


def paginate(blocks: list[tuple[str, str]], limit: int = LIMIT) -> dict[str, str]:
    """{relative path: content}: CHANGELOG.md, then changelog/<oldest>-<newest>.md archives, split on eras."""
    eras: list[list[tuple[str, str]]] = []
    for version, text in blocks:
        if eras and era(eras[-1][0][0]) == era(version):
            eras[-1].append((version, text))
        else:
            eras.append([(version, text)])
    size = lambda page: sum(len(t) for _, t in page)
    pages: list[list[tuple[str, str]]] = [[]]
    for group in eras:
        if pages[-1] and size(pages[-1]) + size(group) > limit:
            pages.append([])
        pages[-1].extend(group)
    files, links = {}, []
    for page in pages[1:]:
        newest, oldest = era(page[0][0]), era(page[-1][0])
        name = f"changelog/{oldest}-{newest}.md" if oldest != newest else f"changelog/{oldest}.md"
        files[name] = f"# Empyrean changelog, {oldest} to {newest}\n\n" + "\n".join(t for _, t in page)
        links.append(f"- [{oldest} to {newest}]({name})")
    older = "\n## Older releases\n\n" + "\n".join(links) + "\n" if links else ""
    files["CHANGELOG.md"] = HEADER + "\n" + "\n".join(t for _, t in pages[0]) + older
    return files


def write(root: Path, files: dict[str, str]) -> None:
    for stale in (root / "changelog").glob("*.md"):
        stale.unlink()
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def self_test() -> None:
    core = ("# x\n\nintro\n\n## Unreleased\n- pending\n\n"
            "## 0.10.1\n- **Fix** see [init](init.md), [nuget](https://nuget.org).\n\n"
            "## 0.9.0\n### Upgrade\n```\n### not a heading\n```\n\n"
            "## Older releases\n- [0.1](changelog/0.1.md)\n")
    archive = "## 0.2.0\n- old\n"
    ui = "## 0.10.0\n- ui change\n"
    blocks = combine({"Arcodiant.Empyrean.Ui": [ui], CORE: [core, archive]})
    out = "\n".join(t for _, t in blocks)
    assert "pending" not in out and "Older releases" not in out
    assert out.index("## 0.10.1") < out.index("## 0.10.0") < out.index("## 0.9.0") < out.index("## 0.2.0")
    assert "see init, [nuget](https://nuget.org)." in out
    assert "#### Upgrade" in out and "\n### not a heading" in out
    files = paginate(blocks, limit=60)
    assert sorted(files) == ["CHANGELOG.md", "changelog/0.2.md", "changelog/0.9.md"], sorted(files)
    assert "## 0.10.1" in files["CHANGELOG.md"] and "## 0.10.0" in files["CHANGELOG.md"]
    assert "(changelog/0.9.md)" in files["CHANGELOG.md"]
    print("self-test OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 2:
        write(Path(sys.argv[1]), paginate(combine({pid: changelog_files(d) for pid, d in published().items()})))
    else:
        raise SystemExit(__doc__)
