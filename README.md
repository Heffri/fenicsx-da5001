# FEniCSx for DA5001 (static site)

A static website (GitHub Pages) that explains FEniCSx (dolfinx 0.11, Python 3.12) line by line for the finite element exercises of DA5001 Numerical Analysis II. The tutorial explains; students write their own code. There is no server code. `.nojekyll` tells GitHub Pages to serve the files as they are.

## Build

```
python build.py
```

Stdlib only. It reads `parts/chNN.html` (chapter body fragments) and `parts/errors_*.json` (lists of `{error, cause, fix, section}`), and writes `index.html`, `chNN.html` and `errors.html`. Missing parts are skipped. At the end it checks every internal link, anchor and `img src`, and prints problems. The `setup/` link is not checked (the setup guide is added separately).

## Layout

- `parts/` sources: fragments and error lists. Edit these, not the generated pages. Files starting with `_` (for example `_demo.html`) are ignored.
- `assets/site.css`, `assets/site.js` styling and behaviour (KaTeX, highlight.js, a plain Copy button on every code, command and output box, long code lines wrap, walkthrough highlighting, done ticks, theme toggle, error filter).
- `img/` figures produced by running the programs.
- `index.html`, `ch*.html`, `errors.html` generated. Commit them.
- `setup/` the install guide, placed here by hand.

## Private test scripts

The scripts that check the tutorial code live in `../fenicsx_tutorial_tests/` and are not part of the site.
