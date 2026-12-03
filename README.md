# Report Maker

A local, single-page tool for writing penetration test and bug bounty reports and exporting them to Microsoft Word (`.docx`) or platform-ready Markdown easier. No server, no account, no build step: open `index.html` in Chrome or Edge.

![Report Maker editor](docs/screenshot.png)

> For authorised security testing only. You are responsible for handling client data according to your engagement rules.

## Features

- **Findings editor**: Bug ID, vulnerability name, affected target/parameter, description, impact, proof of concept, recommendation, references, OWASP Top 10 categories and retest status.
- **CVSS 3.1 and 4.0 calculators**: click the metrics or paste a vector; the score and severity are computed live. CVSS 4.0 uses the official FIRST calculator and carries its full metric set — Base, Supplemental, Environmental and Threat — with the calculator's own value labels and hover descriptions; the optional groups fold behind a toggle, and the whole metric panel folds away once you are done.
- **23 built-in vulnerability templates** (XSS, SQLi, IDOR, SSRF, CSRF, XXE, file upload, clickjacking, weak TLS, ...) in **English and Bahasa Indonesia**, with CVSS 3.1 + 4.0 vectors, numbered recommendations and OWASP Top 10:2025 references. Save your own findings as templates too.
- **Proof of concept that writes itself in order**: numbered steps (Enter adds the next step, Word-style renumbering), screenshots by paste/drag/browse, each screenshot placed under a chosen step and reorderable.
- **Word export**
  - *Default layout*: cover page, optional executive summary with severity chart, optional scope & methodology, findings summary table, one section per finding.
  - *Your own Word templates*: design the report in Word, add `+++ … +++` placeholders, upload it once. Screenshots shrink to fit the table cell they sit in.
  - Findings are always sorted from Critical to Informational, and Bug IDs (`PREFIX-01`, `-02`, ...) follow that order.
- **Bug bounty Markdown** for HackerOne, Bugcrowd, Intigriti, YesWeHack and RedStorm (P1–P5 priority where the platform uses it).
- **Several reports** side by side, each saved automatically in the browser; `.json` backup and restore.
- **Report language**: English or Bahasa Indonesia (labels, dates and built-in template text). Severity names always stay in English.
- **Offline wording tidy-up** (English): formalises informal phrasing with fixed rules, no AI.
- Keyboard shortcuts, search, duplicate finding, "Save As" that remembers the last folder.

## Quick start

1. Download or clone this repository.
2. Open `index.html` in **Chrome** or **Edge** (double-click is fine).
3. Fill in the report details, add findings (or insert a template), then **Export .docx**.

Other browsers are untested. Where the "Save As" API is missing (for example Firefox), exports go to the Downloads folder.

An internet connection is needed for the two document libraries and the fonts (see [Data and privacy](#data-and-privacy)).

## Writing a report

| Area | What to know |
|---|---|
| Report panel | Title, client, tester, **Bug ID prefix** (e.g. `PT` → `PT-01`; leave empty to type IDs by hand), date, report language, and *Scope & methodology* (targets, testing period, methodology, tools). |
| Findings list | Search with `/`. *Sort by severity* reorders the list; exports are always sorted. ✓ marks a fixed finding, ◌ an accepted risk. |
| Templates | Pick a vulnerability and **Insert**: it fills the current finding if it is empty, otherwise adds a new one. `{{target}}` and `{{client}}` are replaced on export. Switching the report language also switches template text you have not edited. |
| CVSS | Choose 3.1 or 4.0, click every metric or paste a vector. `− CVSS` folds the metrics; the vector, score and severity stay visible. Scores of 0.0 are reported as *Informational*. |
| Proof of concept | Enter = next step, Shift+Enter = a new line inside the same step (for HTTP requests). Backspace right after a number removes the number. |
| Screenshots | Paste (`Ctrl+V`), drag & drop or browse. A new screenshot goes under the last step; change it with the dropdown, reorder with ← →. |
| Recommendation | Start a line with `1. ` for a numbered list, or just write a paragraph. |
| OWASP Top 10 | Add one or more categories (2025 first, 2021 as a fallback, or type your own); remove one with ×. |

## Word export

### Default layout

The *Export* panel has three optional sections for the Default layout: **Executive summary + chart**, **Scope & methodology** and **Finding status** (for retests). Custom Word templates ignore these switches and show only what their placeholders use.

### Your own Word template

Design the document in Word (logo, cover, tables, fonts), type placeholders where data should go, then use **Export → + Add .docx**. `sample-template.docx` is a complete example; open it in Word to see the syntax.

| Placeholder | Value |
|---|---|
| `+++INS title+++` `client` `target` `tester` `date` `count` | Report details |
| `+++INS scope+++` `period` `methodology` `tools` | Scope & methodology |
| `+++INS summary.critical+++` `.high` `.medium` `.low` `.info` `.total` | Finding counts |
| `+++FOR f IN findings+++` … `+++END-FOR f+++` | Repeats its content once per finding (sorted by severity) |
| `$f.no` `$f.bugId` `$f.name` `$f.target` `$f.severity` `$f.score` `$f.cvssVersion` `$f.vector` `$f.owasp` `$f.status` `$f.desc` `$f.impact` `$f.poc` `$f.rec` `$f.refs` | Finding fields, e.g. `+++INS $f.name+++` |
| `+++FOR s IN $f.steps+++` `+++INS $s.text+++` `+++FOR img IN $s.images+++` `+++IMAGE poc($img)+++` `+++END-FOR img+++` `+++END-FOR s+++` | PoC steps, each followed by its screenshots |
| `+++FOR img IN $f.images+++` `+++IMAGE poc($img)+++` `+++END-FOR img+++` | All screenshots in one place |

Screenshots are scaled to the width of the table cell that holds `IMAGE poc(...)` (read from the template). `poc($img, 10)` forces a width of 10 cm, which is needed in merged cells. A `FOR`/`END-FOR` pair in table rows of their own repeats the rows between them, which is how the summary table in `sample-template.docx` works.

Uploaded templates are stored in the browser. Keep the original `.docx` so you can add it again.

### Private templates

To keep templates you may not publish (course or company formats) built into your copy without committing them, create `word-templates.local.js` next to `index.html`:

```js
window.WORD_TEMPLATES_LOCAL = [
  {name: "My company", b64: "<base64 of the .docx>"},
];
```

The file is listed in `.gitignore`. A base64 string can be made with `base64 -w0 template.docx` (Linux), `certutil -encode` (Windows) or a few lines of Python.

## Bug bounty Markdown

Pick a platform in the *Export* panel and use **Copy finding as Markdown**. Steps stay a numbered list, request/response lines between steps become code blocks, and the CVSS score is turned into a suggested P1–P5 priority for Bugcrowd and RedStorm. Attach the screenshots on the platform itself.

## Keyboard shortcuts

| Keys | Action |
|---|---|
| `Ctrl+S` | Save .json backup |
| `Ctrl+E` | Export .docx |
| `Alt+N` | New finding |
| `Alt+C` | Duplicate finding (target, PoC and screenshots start empty) |
| `Alt+↑` / `Alt+↓` | Previous / next finding |
| `/` | Search findings |

## Data and privacy

- **Reports never leave your computer.** Everything is stored in the browser's IndexedDB (screenshots included) and exported files are written locally. There is no backend and no telemetry.
- The page loads three external resources:
  - `docx@8.5.0` and `docx-templates@4.15.0` from jsDelivr, pinned to exact versions and checked with Subresource Integrity hashes, so a modified file is refused.
  - IBM Plex fonts from Google Fonts. For a fully offline copy, remove the Google Fonts `<link>`: system fonts are used instead.
- Browser data is per browser and per profile. Clearing site data deletes saved reports, so use **Save .json** for backups. Backups contain client data, which is why `.gitignore` excludes `*.json`, `*.docx` and `*.pdf`.
- Word templates can contain code (that is how `+++ … +++` commands work). They run in the library's sandbox, but only add `.docx` templates you trust.

See [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

## Self-test

Open `index.html#selftest`. It checks the CVSS 3.1/4.0 maths, the wording rules, PoC numbering, template data, language switching and more. The page title reads `SELFTEST PASS`, or names the first failing check.

## Project structure

```
index.html                  the whole app (HTML, CSS, JavaScript)
templates.js                built-in vulnerability templates (EN + ID)
word-templates.js           built-in Word templates (base64), generated
sample-template.docx        example Word template with placeholders
cvss40.js                   FIRST CVSS v4.0 calculator (third-party, BSD-2-Clause)
cvss_config.js              FIRST CVSS v4.0 metric labels + tooltips (third-party, BSD-2-Clause)
cvss40.LICENSE.txt          their licence
tools/build_sample_template.py   rebuilds sample-template.docx and word-templates.js
docs/screenshot.png         README image (fictional data)
```

Built-in vulnerability templates live in `templates.js`: English fields, an `id` block for Bahasa Indonesia, `cvssVector` (3.1) and `cvss4Vector` (4.0). Their OWASP reference uses the newest Top 10 edition that covers the CWE (2025, then 2021, 2017, ...).

## Third-party components

| Component | Use | Licence |
|---|---|---|
| [docx](https://github.com/dolanmiu/docx) 8.5.0 | Builds the Default Word layout | MIT |
| [docx-templates](https://github.com/guigrpa/docx-templates) 4.15.0 | Fills custom Word templates | MIT |
| [FIRST CVSS v4.0 calculator](https://github.com/RedHatProductSecurity/cvss-v4-calculator) | CVSS 4.0 scoring (`cvss40.js`) and metric labels + tooltips (`cvss_config.js`) | BSD-2-Clause |
| [IBM Plex Sans / Mono](https://github.com/IBM/plex) via Google Fonts | Interface fonts | SIL Open Font License 1.1 |

OWASP Top 10 and CWE names are used as references to [owasp.org](https://owasp.org/Top10/2025/) and [cwe.mitre.org](https://cwe.mitre.org/).

## License

[MIT](LICENSE). `cvss40.js` and `cvss_config.js` keep their own BSD-2-Clause licence.
