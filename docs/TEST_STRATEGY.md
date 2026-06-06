# Test Strategy — News Management System

## Overview

The project implements a comprehensive multi-layer testing system following the test pyramid model, totaling **500+ automated test cases** across 6 testing layers.

## Test Pyramid

```
           /\
          /  \              Security Testing (OWASP ZAP + Python)
         /    \             8 scripted checks + automated scan
        /------\            
       /        \           UI Automation
      /          \          Playwright 110+ | Selenium 80+
     /------------\         
    /              \        API Automation (requests + pytest)
   /                \       100+ cases, 7 test modules
  /------------------\      
 /                    \     Java Integration Tests
/                      \    Testcontainers + MySQL, 40+ cases
────────────────────────
                          Java Unit Tests
                          JUnit 5 + Mockito + H2, 134 cases
                          Frontend Unit Tests
                          Vitest + Vue Test Utils, 21 cases
```

## Layer Details

### 1. Java Unit Tests (134 tests)
- **Framework:** JUnit 5 + Mockito + H2
- **Scope:** Service layer (mocked Mappers), Mapper layer (H2 in-memory), Utility classes
- **Coverage target:** Line ≥ 75%, Branch ≥ 65%
- **Run:** `mvn test -f backend/pom.xml`

### 2. Frontend Unit Tests (21 tests)
- **Framework:** Vitest + Vue Test Utils
- **Scope:** Pinia stores, utility functions, composables
- **Run:** `npx vitest run`

### 3. Java Integration Tests (target: 40+)
- **Framework:** Spring Boot Test + Testcontainers + MySQL 8.0
- **Scope:** Controller → Service → Mapper → MySQL full chain
- **Run:** `mvn verify -f backend/pom.xml -P integration`

### 4. Python API Automation (62 test functions)
- **Framework:** pytest + requests + Allure
- **Structure:** Common layer (HttpClient, DBHelper, data_generator) → Module Clients → Test modules
- **Test modules:** auth (12), news (11), category (9), user (11), comment (7), upload (4), contract (8)
- **Features:** Multi-role fixtures, JSON Schema validation, pagination contract checks
- **Run:** `pytest tests/api/ -v -n auto --alluredir=reports/allure-results`

### 5. Python UI Automation — Playwright (110+ cases)
- **Framework:** pytest + Playwright + Allure
- **Pattern:** Page Object Model
- **Test modules:**
  - `test_login.py` — 20 cases (normal/error/edge/logout/parametrized)
  - `test_news.py` — 25 cases (list/search/CRUD/approval/filter/pagination)
  - `test_category.py` — 12 cases (list/CRUD/edge)
  - `test_user.py` — 18 cases (list/CRUD/search/edge)
  - `test_rbac.py` — 15 cases (viewer/editor/admin permission visualization)
  - `test_security.py` — 20 cases (XSS/SQLi/IDOR/JWT/CSRF/file upload)
- **Browsers:** Chromium, Firefox, WebKit
- **Run:** `pytest tests/ui_playwright/ -v --browser=chromium --alluredir=reports/allure-results`

### 6. Python UI Automation — Selenium (80+ cases)
- **Framework:** pytest + Selenium WebDriver + Allure
- **Pattern:** Page Object Model
- **Test modules:**
  - `test_login.py` — 20 cases
  - `test_news.py` — 20 cases
  - `test_category.py` — 10 cases
  - `test_user.py` — 12 cases
  - `test_cross_browser.py` — 8 cases (Chrome/Firefox/Edge cross-compat)
- **Features:** Explicit waits, JavaScript Executor, Selenium Grid support, headless mode
- **Run:** `pytest tests/ui_selenium/ -v --browser=chrome --headless`

### 7. Performance Testing
- **Locust:** Python-based, 3 profile levels (smoke/load/stress)
- **JMeter:** GUI-based complex scenario orchestration, `.jmx` in version control
- **Metrics:** TPS, P50/P95/P99 latency, error rate

### 8. Security Testing
- **OWASP ZAP:** Automated active scan (baseline + full scan) via bash script
- **Python Security Suite:** 8 test categories (SQLi/XSS/JWT forgery/IDOR/rate limiting/file upload bypass)

## CI/CD Integration

| Event | Trigger | Tests Run |
|-------|---------|-----------|
| PR to main | Auto | Lint + Unit + Integration + Coverage + API + Playwright + Selenium + Dependency scan |
| Push to main | Auto | All PR checks + Allure report published to GitHub Pages |
| Nightly (2:00 AM) | Schedule | All tests + Multi-browser + Performance smoke + ZAP scan |
| Tag `v*` | Auto | Build JAR + Build dist/ + Docker images + Push to GHCR |

## Quality Gates

| Metric | Threshold |
|--------|-----------|
| Java line coverage | ≥ 75% |
| Java branch coverage | ≥ 65% |
| Frontend line coverage | ≥ 70% |
| Frontend branch coverage | ≥ 60% |
| ESLint / Checkstyle | 0 violations |

## Running Tests Locally

```bash
# Java unit tests
cd backend && mvn test

# Java integration tests
cd backend && mvn verify -P integration

# Frontend unit tests
cd frontend && npx vitest run

# Python API tests
pip install -r tests/requirements.txt
pytest tests/api/ -v -n auto

# Python Playwright tests
python -m playwright install chromium
pytest tests/ui_playwright/ -v --browser=chromium

# Python Selenium tests
pytest tests/ui_selenium/ -v --browser=chrome --headless

# Performance smoke test
locust -f tests/performance/locustfile.py --headless -u 10 -t 2m

# Security scan
bash tests/security/zap_scan.sh http://localhost:8088
python tests/security/security_test_cases.py --base-url http://localhost:8088 -v
```

## Test Data Management

- **Faker (zh_CN):** Dynamic test data generation
- **DBHelper:** Direct DB access for data setup/cleanup
- **Seed SQL:** Deterministic seed data in `docker/init.sql` and `tests/test_data/seed/`
- **Pre-built accounts:** admin / editor / viewer (password: admin123)
