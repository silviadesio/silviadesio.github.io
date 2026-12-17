# Silvia De Sio — Data Analytics Portfolio

Personal portfolio website, bilingual (English / Italian), static HTML, CSS and JavaScript. No build step: open `index.html` in a browser.

## Pages

| Page | Content |
|---|---|
| `index.html` | Home: profile, approach, selected work, contacts, CV download |
| `turtle-games.html` | 01 · Customer analytics — regression, clustering and review sentiment for a retailer |
| `industrial-analytics.html` | 02 · Models for industry — physics-based energy, alloy and lime models (method only, no plant data) |
| `dashboards.html` | 03 · Decision support — project-governance dashboard with rules computed in Python |
| `dashboards/governance-demo.html` | Interactive static version of the dashboard (synthetic data, Italian interface) |

## Structure

- `styles.css`, `script.js` — shared layout and the EN/IT language switch (choice stored in the browser)
- `turtle-case.css`, `industrial.css`, `dashboards.css` — case-study pages
- `assets/` — images, charts, CV
- `chart-sources/` — scripts and data used to generate the Turtle Games charts and validation

## Data

All data shown are either public course data (Turtle Games), illustrative textbook values (industrial models) or synthetic (dashboard). No confidential company data are included.

## Publishing

The site is static and can be hosted on GitHub Pages: push the folder to a repository and enable Pages on the main branch (root folder).
