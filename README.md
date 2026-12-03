# OpenVario website

The source of [openvario.de](https://openvario.de/). This repository replaces
the Drupal wiki; openvario.org is moving here.

Static site, one page per topic: page text is in `content/`, the shared header
and nav are `layout.html`, looks are `style.css`, pictures are in `images/`.
The page list and the navigation are defined in `build.py`. See
[`AGENTS.md`](AGENTS.md) for the full conventions.

## Building

```sh
python3 build.py        # wrap content/ in layout.html, write html/
pre-commit install
```

The generated pages are written to `html/` and committed — always commit the
rebuilt pages together with their source change; the `HTML build check`
pre-commit hook refuses commits where they diverge. Pull requests run the same
checks via `.github/workflows/pre-commit.yml`.

## Deploying

Pushes to `main` (in the Openvario repository) upload the site to the web
server over FTP via `.github/workflows/ftp.yml`. The documentation lives
separately at [openvario.de/documentation](https://openvario.de/documentation/)
and deploys from the
[documentation repository](https://github.com/Openvario/documentation); the
website deploy does not touch that directory.
