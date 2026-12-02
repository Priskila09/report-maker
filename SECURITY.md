# Security policy

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private reporting instead: **Security → Report a vulnerability** on this repository. Include the steps to reproduce, the browser and version, and the impact you expect.

You should receive a reply within a week. Fixes are released on the `main` branch; there are no older supported versions.

## Security model

Report Maker is a static page that runs entirely in the browser.

- **No server, accounts or secrets.** The repository contains no API keys and needs no `.env` file.
- **Local data.** Reports, screenshots and templates are stored in the browser (IndexedDB) of the person using the tool, and exports are written to their disk. Nothing is uploaded.
- **External code.** `docx` and `docx-templates` are loaded from jsDelivr at pinned versions with Subresource Integrity, so the browser refuses a modified file. Fonts come from Google Fonts.
- **Word templates execute code.** `docx-templates` evaluates the JavaScript inside `+++ … +++` commands. It runs in the library's sandbox, but a malicious template could still misbehave. Only add templates from people you trust.
- **Client data in Git.** Exported reports and `.json` backups contain client information. `.gitignore` excludes `*.docx` (except `sample-template.docx`), `*.json` and `*.pdf`. Check `git status` before every commit.

In scope for reports: anything that could leak report data out of the browser, run untrusted code outside the template sandbox, or corrupt or lose saved reports.
