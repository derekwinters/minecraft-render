# GitHub Actions

The reusable composite actions (under `.github/actions/`) and workflows
(under `.github/workflows/`) that check pull requests, render every
blueprint and publish this site to GitHub Pages.

!!! note "Placeholder"
    This page is filled in by #34 (reusable actions, reusable render
    workflow and pull request checks) and #36 (render everything and deploy
    to GitHub Pages on every push to `main`).

Until then, the same steps run locally:

```
python -m unittest discover -s tests          # library and tool tests
python -m blockrender.blueprint check         # validate every blueprint.toml
python -m blockrender.tools render --all      # render every blueprint into site-renders/
mkdocs build --strict                         # build the site
```
