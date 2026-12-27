<div align="center">

<img src="docs/images/banner.svg" alt="PayGuard: tests that stop money being spent twice" width="100%">

![CI](../../actions/workflows/ci.yml/badge.svg)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-31_tests-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?style=for-the-badge&logo=selenium&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**[Demo](#-live-demo)** | **[Defect scorecard](#-does-the-suite-catch-real-bugs)** | **[Quick start](#-quick-start)** | **[QA documents](#-qa-documents)**

</div>

## 🎬 Live demo
<p align="center"><img src="docs/images/demo.gif" alt="A successful transfer, then one rejected for insufficient balance" width="340"></p>

## 🐞 Does the suite catch real bugs?
Six realistic defects can be switched on in the app. `scorecard.py` plants them one at a
time and checks that the tests fail.

<img src="docs/images/scorecard.svg" alt="Scorecard replay showing all six planted defects caught" width="100%">

<details>
<summary><b>View the results as a table</b></summary>

| Planted defect | Business risk | Result |
|---|---|---|
| Race condition | Same money spent twice | ✅ Caught |
| No idempotency | Retry charges twice | ✅ Caught |
| Overdraft | Balance goes negative | ✅ Caught |
| Negative amount | Money pulled from receiver | ✅ Caught |
| Self transfer | Invalid transaction accepted | ✅ Caught |
| Lost ledger entry | Books do not balance | ✅ Caught |

</details>

## 🧪 Test coverage
| Layer | Tests | What is verified |
|---|---|---|
| API (pytest + requests) | 28 | validation, boundaries, idempotency, concurrency |
| Database (SQL) | 1 | double-entry ledger reconciliation |
| UI (Selenium, Page Object Model) | 2 | success and failure messages |

```mermaid
flowchart LR
    T[pytest suite] -->|HTTP| A[Flask wallet API]
    T -->|browser| U[Transfer screen] --> A
    A --> D[(SQLite)]
    T -->|SQL checks| D
```

## 🚀 Quick start
You need Python 3.10+ and Chrome or Firefox.

```bash
git clone <this-repo-url>
cd payguard
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v
```

| Command | Purpose |
|---|---|
| `pytest -m smoke` | critical path only |
| `pytest -m "not ui"` | API and database tests, no browser |
| `BROWSER=firefox pytest` | run in Firefox (PowerShell: `$env:BROWSER="firefox"; pytest`) |
| `python scorecard.py` | plant every defect and score the suite |
| `python -m app.wallet` | open the app at http://127.0.0.1:5000 |

The HTML report is written to `reports/report.html`. Failed UI tests save a screenshot.

## 📁 Project structure
```
app/          wallet service (system under test)
pages/        page objects
tests/        api/  db/  ui/  and shared fixtures
docs/         test plan, test cases, sample bug report
scorecard.py  defect detection check
.github/      CI: lint, tests on two browsers, scorecard
```

## 📋 QA documents
[Test plan](docs/TEST_PLAN.md) · [Test cases](docs/TEST_CASES.md) · [Sample bug report](docs/BUG_REPORT.md)

## ⚠️ Limitations
A portfolio project, not production payment software: no authentication or load testing.
Defects are planted deliberately, and the race condition adds a short delay so it reproduces reliably.

## 👤 Author
**Abdul Samad**
