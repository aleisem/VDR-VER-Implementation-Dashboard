# Northgate Cloud Services: VDR/VER Executive Dashboard

A single-file executive dashboard that tracks implementation of the FedRAMP 2026 **Vulnerability Detection and Response (VDR)** and **Vulnerability Evaluation and Reporting (VER)** rulesets. It is written for a CEO and CFO and answers three questions:

1. Did we meet the December 7, 2026 deadline for every required (MUST and MUST NOT) rule?
2. Are the remaining rules on track for the January 1, 2027 internal target, and where are the gaps?
3. What do our tools (Wiz, Paramify, and Slack) cover, and what coverage would we lose without each one?

> **Portfolio project.** Northgate Cloud Services is a fictional company. The workbook is sample data and does not describe a real environment. Built by Priority One Consulting.

![Dashboard overview](docs/dashboard-overview.png)

## Quick start

Open `northgate-vdr-ver-dashboard.html` in any modern browser (Chrome, Edge, Safari, or Firefox). The data is already in the file, and nothing needs to be installed. The file makes no network requests, so it works offline, as an email attachment, or as a static page.

## Highlights

- **Headline tiles:** required rules against the FedRAMP deadline, remaining rules against the internal target, overall and per-ruleset implementation, open gaps, and a countdown to the end of the grace period.
- **Implementation status:** stacked status bars by ruleset, force (MUST, MUST NOT, SHOULD, SHOULD NOT, MAY), and rule group, plus a rule-by-rule heatmap with tooltips and a details side panel.
- **Burn-up trend:** percent implemented over time, with markers for the three key dates and a dashed line showing the pace needed to reach 100% by the internal target.
- **Gap table:** every open rule with its blocker, owner, contributors, tools, due date, and days remaining. You can sort it, search it, and export it as CSV.
- **Tool ROI:** coverage per tool, sole versus joint coverage, the rules lost without each tool (with before-and-after bars), a matrix of tool combinations by rule group, and the implementation rate per tool.
- **Insights:** plain-language findings computed from the data, which update whenever a new spreadsheet is loaded.
- **Filters:** ruleset, rule group, force (with Required and Recommended-and-optional quick picks), status, domain, tool, and contributor. Filters apply to every view.
- **Data notes:** the cleaning steps applied, flagged data issues, built-in reconciliation checks, and the parsed force for every rule.
- **Print:** a landscape print stylesheet for Export to PDF.

## Updating the data (no technical skills needed)

1. Open the dashboard in a browser.
2. Click **Load spreadsheet**, or drag the updated `.xlsx` file onto the page. The file is read inside your browser and is never uploaded.
3. Every tile, chart, table, insight, and filter refreshes. A banner confirms which file is showing.
4. Click **Save updated dashboard** to download `Northgate-VDR-VER-dashboard-YYYY-MM-DD.html`. Keep or share that file: it opens with the new data and the full trend history.

If the workbook is missing the `Master combined` sheet or any of the expected columns, the dashboard explains what is missing and keeps the current data on screen.

Each load adds a trend snapshot for that day, replacing any earlier snapshot from the same day. Loaded data is not stored anywhere (no cookies and no local storage) except in a saved copy.

## Workbook format

Only the sheet named **`Master combined`** is read. Every row is one applicable rule. Columns are matched by header name, so their order does not matter.

| Header | Contents |
|---|---|
| Phase | `Implemented`, `In Progress`, or `Planned` |
| Control ID | Rule ID in the form `RULESET-GROUP-RULE`, for example `VDR-CSO-FAV` |
| Domain | Working category, for example Detection or Reporting |
| Control Name | FedRAMP rule name |
| Key Implementation Focus | The implementation statement, then a `Force: ...` line, then a `Blocker: ...` line for rules that are not implemented |
| Owner | Accountable group |
| Contributor(s) | Contributing groups, comma-separated |
| Tool | Tools required to satisfy the rule, comma-separated. When several are listed, all of them are needed. |

Due dates follow from the force: MUST and MUST NOT rules are due on the FedRAMP deadline, and SHOULD, SHOULD NOT, and MAY rules are due on the internal target. An open rule past its due date is flagged **Overdue**.

## Project structure

| Path | Purpose |
|---|---|
| `northgate-vdr-ver-dashboard.html` | The built dashboard, the file you open and share. |
| `dashboard_template.html` | Source for the page: layout, styles, configuration, and the whole data pipeline (parsing, cleaning, flagging, and metrics). |
| `build_dashboard.py` | Build script. It embeds the workbook, the trend history, and the vendored libraries into the template. It contains no data logic. |
| `vendor/` | Vendored [SheetJS](https://sheetjs.com) (`xlsx.mini.min.js`, Apache-2.0) and [Chart.js](https://www.chartjs.org) 4.4.1 (`chart.umd.min.js`, MIT). |
| `Northgate-Cloud-Services-VDR-VER-Requirements.xlsx` | Sample source workbook. |
| `Northgate-VDR-VER-Dashboard-Master-Prompt.md` | The project specification. |
| `docs/` | README assets. |

## Building from source

Requires Python 3.8 or later (standard library only).

```bash
python3 build_dashboard.py
```

Options:

```bash
python3 build_dashboard.py --workbook path/to/file.xlsx --out my-dashboard.html
```

To seed the burn-up trend with past snapshots, add a `status_history.csv` file next to the script before building:

```csv
date,vdr_implemented,vdr_total,ver_implemented,ver_total,required_implemented,required_total
2026-11-25,10,18,9,19,12,16
```

The browser parses the embedded workbook with the same pipeline it uses for **Load spreadsheet**, so the built file and a browser-loaded file always produce identical numbers.

## Configuration

The config block is at the top of `dashboard_template.html`. Edit it, then rebuild.

| Setting | Default | Meaning |
|---|---|---|
| `REQUIRED_DEADLINE` | `2026-12-07` | FedRAMP migration deadline; due date for MUST and MUST NOT rules |
| `INTERNAL_TARGET` | `2027-01-01` | Internal target; due date for SHOULD, SHOULD NOT, and MAY rules |
| `GRACE_PERIOD_END` | `2027-03-07` | End of FedRAMP's automatic grace period |
| `AS_OF_DATE` | `2026-12-09` | Date treated as "today" for all countdowns. Set it to `null` to use the viewer's real date. |
| `TOOL_ANNUAL_COST` | `{}` | Optional annual cost per tool, e.g. `{"Wiz": 0, "Paramify": 0, "Slack": 0}`. When it is empty, the cost view is hidden. |
| `AUTHOR_CREDIT` | `Built by Priority One Consulting` | Footer credit. Leave it empty to hide the credit. |

## Data integrity

- Every number comes from the workbook. Nothing is estimated, and no trend history is invented.
- Each time data loads, the dashboard checks that its counts add up: VDR plus VER equals the total, rule groups sum to their ruleset, force and status counts sum to the total, tool combinations sum to the total, and coverage lost equals sole plus joint coverage. The results appear in **Data notes**.
- The dashboard flags, rather than silently fixes: duplicate Control IDs, blank Phase or Tool cells, malformed IDs, missing or unrecognized force values, unexpected Phase values, open rules with no blocker, and any MUST or MUST NOT rule that is not implemented. That last flag also appears as an alert at the top of the page.
- Every workbook cell is treated as plain text and escaped before it is displayed. A Content Security Policy blocks all network access.

## References

- FedRAMP 2026: [Vulnerability Detection and Response](https://www.fedramp.gov/2026/reference/vulnerability-detection-and-response/)
- FedRAMP 2026: [Vulnerability Evaluation and Reporting](https://www.fedramp.gov/2026/reference/vulnerability-evaluation-and-reporting/)

## Disclaimer

Northgate Cloud Services is a fictional company. This repository contains sample data for a portfolio project and does not describe a real environment. Wiz, Paramify, Slack, and Jira are named only to illustrate a realistic toolset; this project is not affiliated with or endorsed by those companies or by FedRAMP.
