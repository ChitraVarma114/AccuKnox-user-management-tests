# AccuKnox QA Trainee Assignment

This repository contains solutions to both problem statements of the AccuKnox
QA Trainee practical assessment.

- **Problem Statement 1** — End-to-end manual + automated tests for the
  OrangeHRM User Management module, built with Playwright (Python) using the
  Page Object Model. *(this README, below)*
- **Problem Statement 2** — Two scripting objectives (System Health Monitor and
  Application Health Checker). See [`problem-2-scripts/README.md`](problem-2-scripts/README.md).

## Repository Structure

```
AccuKnox-user-management-tests/
├── README.md                     # this file (Problem 1 + overview)
├── requirements.txt              # Playwright / pytest dependencies
├── conftest.py                   # pytest + Playwright configuration
├── pages/                        # Page Object Model
│   ├── base_page.py
│   ├── login_page.py
│   └── admin_page.py
├── tests/
│   └── test_user_management.py   # automated test cases
└── problem-2-scripts/            # Problem Statement 2
    ├── README.md
    ├── requirements.txt
    ├── system_health_monitor.py
    └── app_health_checker.py
```

---

# Problem Statement 1 — User Management E2E (OrangeHRM)

Automated test suite for the User Management module of the
[OrangeHRM demo](https://opensource-demo.orangehrmlive.com/web/index.php/auth/login),
covering: navigate to Admin, add a user, search, edit, validate the update, and
delete the user. A manual test-case document accompanies this repository.

## Setup

1. Clone the repo and enter it:
   ```bash
   git clone https://github.com/<your-username>/AccuKnox-user-management-tests.git
   cd AccuKnox-user-management-tests
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   playwright install
   ```

## Running the Tests

Run all tests headed (visible browser):
```bash
pytest --headed --browser chromium
```

Run headless:
```bash
pytest
```

Run a single test:
```bash
pytest tests/test_user_management.py::test_add_new_user --headed
```

## Playwright Version

Playwright **1.47.0** (Python), pytest-playwright **0.5.2**.

## Notes

- Credentials (`Admin` / `admin123`) are the public demo credentials shown on the
  OrangeHRM login page — not a secret in this context.
- Selectors are written against the live demo's DOM; OrangeHRM occasionally tweaks
  class names, so re-verify selectors if a test fails on element-not-found rather
  than assertion.
- Each run creates a user with a unique, timestamped username so it never collides
  with test data left behind on the shared demo instance by previous runs.

## Test Execution Status

| # | Test Case | Status |
|---|-----------|--------|
| 1 | Navigate to Admin module | ✅ Pass |
| 2 | Add a new user | ✅ Pass |
| 3 | Search the newly created user | ✅ Pass |
| 4 | Validate updated details | ✅ Pass |
| 5 | Edit user details | ⚠️ Known issue (see below) |
| 6 | Delete the user | ⚠️ Known issue (see below) |

4 of 6 automated tests pass reliably against the live demo instance.

## Known Issues

- **Edit / Delete (tests 5 & 6):** These two tests intermittently time out
  after the Save/action step while waiting for the user list to reload. The
  edit and delete icons are correctly located (trash icon left, pencil icon
  right, confirmed against the live DOM), and the actions initiate, but the
  post-action wait for the results table is unreliable on the shared public
  demo instance, which is frequently slow and periodically resets its data.
  The manual test cases for edit and delete were verified by hand and pass.
- **Shared demo data:** The OrangeHRM demo is public and accumulates test
  accounts (150+ users at time of writing). To avoid username collisions,
  each run generates a unique, timestamped username.
