# Agent rules for the openvario.de website

This repository builds [openvario.de](https://openvario.de/): a small static
site with one page per topic. `build.py` wraps `content/*.html` in
`layout.html` and writes the finished pages to `html/`, which is committed and
shipped by the FTP deploy (`.github/workflows/ftp.yml`, from the Openvario
repository on pushes to `main`).

## Editing pages

- Page bodies live in `content/<page>.html` — snippets without
  `<html>`/`<body>`, no scripts, images with an `alt` attribute.
- The page shell (head, nav, footer) is `layout.html`; it exposes the
  `{{title}}`, `{{description}}`, `{{canonical}}`, `{{nav}}`, and
  `{{content}}` slots.
- The page list (`PAGES`) and the navigation (`TOP`, `FLIGHT`) are defined in
  `build.py`. Adding a page means adding a file to `content/`, an entry to
  `PAGES`, and usually one to `TOP`.
- Do not hand-edit anything in `html/`; it is generated output and left out
  of git. Commit only the source change; the deploy builds the pages.

## Build and checks

```sh
python3 build.py        # regenerate html/
pre-commit run --all-files
```

`build.py` verifies that every content file has a `PAGES` entry, that all
referenced images exist, and that no slot is left unfilled. The
`HTML build check` pre-commit hook verifies the generated pages against
the build before upload.

The generated pages deliberately use plain HTML: the web server only expands
server-side includes in `.shtml` files, so shared markup is pasted in by
`build.py` at build time.

## Workflows

- `pre-commit.yml` runs Prettier and the build check on pull requests.
- `ftp.yml` uploads the repository to the web server on pushes to `main`
  (Openvario repository only). The documentation site deploys separately to
  `/documentation/` from the
  [documentation repository](https://github.com/Openvario/documentation);
  the FTP deploy does not touch that directory.

## Commit messages

Follow the XCSoar convention: `<scope>: <Imperative summary>` on one line,
no trailing period, prose body for anything nontrivial.
