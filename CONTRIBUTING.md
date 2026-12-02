# Contributing

Thanks for helping. The project is deliberately simple: plain HTML, CSS and JavaScript in `index.html`, with no build step and no package manager.

## Before you open a pull request

1. Open `index.html#selftest` in Chrome or Edge: the page title must read `SELFTEST PASS`. Add a check there for any logic you change.
2. Try your change in the app itself, including a Word export when export code is touched.
3. Never commit real client data: no exported reports, `.json` backups or screenshots from engagements. Use `example.com` style data.

## Common changes

- **Vulnerability templates**: edit `templates.js`. Each entry needs English `desc` / `impact` / `rec`, an `id` block with the Bahasa Indonesia text, `cvssVector` (3.1) and `cvss4Vector` (4.0), numbered recommendations, and references with the newest OWASP Top 10 category first.
- **Sample Word template**: edit `tools/build_sample_template.py`, then run `python tools/build_sample_template.py` to rebuild `sample-template.docx` and `word-templates.js`.
- **Dependencies**: pin an exact version that has been published for a while, and update the `integrity` hash in `index.html`.
