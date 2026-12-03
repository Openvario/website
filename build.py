#!/usr/bin/env python3
"""Build the site pages: wrap content/*.html in layout.html.

Run this after changing content/, layout.html, or the page lists
below. The generated html/ pages are committed and shipped by the FTP
deploy, so the repository always carries the current build.
"""

import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "html"

# Base for the <link rel="canonical"> tag; the pages deploy under /html/.
SITE = "https://openvario.de/html/"

# Every page of the site: file name, <title>, and meta description.
# content/ must contain exactly one file per entry.
PAGES = [
    (
        "index.html",
        "Welcome to Openvario | Openvario",
        "Openvario is a project that aims to create a high performance, open source flight computer.",
    ),
    (
        "flight-computer.html",
        "The Flight Computer - Overview | Openvario",
        "A panel-mounted glide computer with a sunlight-readable display, for individuals and gliding clubs to build.",
    ),
    (
        "mechanics.html",
        "The Flight Computer - Mechanics | Openvario",
        "Housing, 3D model, and pressure-tube connectors for the Openvario flight computer.",
    ),
    (
        "hardware.html",
        "The Flight Computer - Hardware | Openvario",
        "The Openvario flight computer boards: Cubieboard, display, adapter, sensors, and RJ45.",
    ),
    (
        "software.html",
        "The Flight Computer - Software | Openvario",
        "Openvario software: OpenEmbedded Linux, sensor and vario daemons, the boot menu, and XCSoar.",
    ),
    (
        "protocol.html",
        "The Flight Computer - OV Protocol | Openvario",
        "The OpenVario NMEA protocol used between the sensor daemon, vario daemon, and XCSoar.",
    ),
    ("projects.html", "Projects | Openvario", "Openvario projects."),
    (
        "download.html",
        "Download | Openvario",
        "Software images for Openvario, hosted on the project's GitHub page.",
    ),
    (
        "license.html",
        "License | Openvario",
        "Openvario licenses: GPLv3 for software and CC BY-SA for documentation and hardware files.",
    ),
    (
        "variants.html",
        "Variants | Openvario",
        "Display variants of the Openvario flight computer that have been built.",
    ),
]

# Top navigation row.
TOP = [
    ("index.html", "Home"),
    ("flight-computer.html", "The Flight Computer"),
    ("https://openvario.de/documentation/", "Documentation"),
    ("projects.html", "Projects"),
    ("download.html", "Download"),
    ("license.html", "License"),
]

# Sub-navigation, shown below the top row on the flight-computer pages.
FLIGHT = [
    ("flight-computer.html", "Overview"),
    ("mechanics.html", "Mechanics"),
    ("hardware.html", "Hardware"),
    ("software.html", "Software"),
    ("protocol.html", "OpenVario Protocol"),
]

# Links in layout.html and content/ are written relative to the
# repository root; pages deploy one level down, under /html/.
ROOT_RELATIVE_LINKS = [
    ('href="style.css"', 'href="../style.css"'),
    ('src="images/', 'src="../images/'),
    ('href="images/', 'href="../images/'),
]

# The repository root index.html is the hosting redirect page, not a
# generated page; it is the one entry that never ships in html/.
ROOT_INDEX = "index.html"


def link(href, label, current, section=False):
    """Render one nav link; mark the current page and the active section."""
    if href == current:
        attr = ' aria-current="page"'
    elif section:
        attr = ' class="here"'
    else:
        attr = ""
    return f'<a href="{href}"{attr}>{escape(label)}</a>'


def render_nav(current):
    """Render the top navigation, plus the sub-nav on flight-computer pages."""
    in_flight = current in {href for href, _ in FLIGHT}
    items = []
    for href, label in TOP:
        # Highlight "The Flight Computer" as the active section while any
        # of its sub-pages is the current page.
        section = in_flight and href == "flight-computer.html"
        items.append(f"<li>{link(href, label, current, section)}</li>")
    nav = f'<ul class="top">{"".join(items)}</ul>'
    if in_flight:
        sub = "".join(f"<li>{link(href, label, current)}</li>" for href, label in FLIGHT)
        nav += f'<ul class="sub">{sub}</ul>'
    return nav


def check_images(text, source, missing):
    """Collect images/ references that do not exist in the repository."""
    for ref in re.findall(r'(?:src|href)="(images/[^"]+)"', text):
        if not (ROOT / ref).is_file():
            missing.append(f"{source}: {ref}")


def build_page(name, title, description, layout, missing):
    """Fill the layout slots for one page and return it with a trailing newline."""
    body = (CONTENT / name).read_text().strip()

    bare = re.findall(r"<img\b(?![^>]*\balt=)[^>]*>", body)
    if bare:
        sys.exit(f"{name} image without alt:\n" + "\n".join(bare))
    check_images(body, name, missing)

    page = (
        layout.replace("{{title}}", escape(title))
        .replace("{{description}}", escape(description))
        .replace("{{canonical}}", escape(SITE + name))
        .replace("{{nav}}", render_nav(name))
        .replace("{{content}}", body)
    )
    if "{{" in page:
        sys.exit(f"unfilled slot in {name}")

    for old, new in ROOT_RELATIVE_LINKS:
        page = page.replace(old, new)
    return page if page.endswith("\n") else page + "\n"


def main():
    missing = []
    layout = (ROOT / "layout.html").read_text()
    check_images(layout, "layout", missing)

    content_files = sorted(p.name for p in CONTENT.glob("*.html"))
    page_files = sorted(name for name, _, _ in PAGES)
    if content_files != page_files:
        sys.exit(f"content files {content_files} != pages {page_files}")

    OUT.mkdir(exist_ok=True)
    for name, title, description in PAGES:
        (OUT / name).write_text(build_page(name, title, description, layout, missing))
        # Pages used to live at the repository root; remove stale copies.
        if name != ROOT_INDEX:
            (ROOT / name).unlink(missing_ok=True)

    if missing:
        sys.exit("missing images:\n" + "\n".join(missing))


if __name__ == "__main__":
    main()
