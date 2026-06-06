# Architecture Design — News Management System v2.0

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        Nginx (:80)                           │
│                   Reverse Proxy + Static                     │
└──────────┬──────────────────────────────┬────────────────────┘
           │ /api/*  /upload/*            │ /*
           ▼                              ▼
┌──────────────────────┐      ┌──────────────────────┐
│   Spring Boot (:8088)│      │   Vue 3 SPA (dist/)  │
│   ┌────────────────┐ │      │   ┌────────────────┐ │
│   │ SecurityFilter │ │      │   │  Vue Router    │ │
│   │ (JWT Auth)     │ │      │   │  (Route Guard) │ │
│   ├────────────────┤ │      │   ├────────────────┤ │
│   │ Controller     │ │      │   │  Views +       │ │
│   │ (REST API)     │ │      │   │  Components    │ │
│   ├────────────────┤ │      │   ├────────────────┤ │
│   │ Service Layer  │ │      │   │  Pinia Store   │ │
│   │ (Business)     │ │      │   │  (State)       │ │
│   ├────────────────┤ │      │   ├────────────────┤ │
│   │ Mapper Layer   │ │      │   │  Axios +       │ │
│   │ (MyBatis-Plus) │ │      │   │  Interceptors  │ │
│   └────────────────┘ │      │   └────────────────┘ │
└──────────┬───────────┘      └──────────────────────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌────────┐  ┌──────────┐
│ MySQL  │  │  Redis   │
│ 8.0    │  │  7.x     │
│ (Data) │  │ (Cache)  │
└────────┘  └──────────┘
```

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | Vue 3 (Composition API) | 3.5+ | UI framework |
| UI Library | Element Plus | 2.14+ | Component library |
| State | Pinia | 3.0+ | State management |
| Router | Vue Router | 4.6+ | SPA routing |
| HTTP | Axios | 1.16+ | HTTP client (interceptors) |
| Charts | ECharts + vue-echarts | 6.0+ | Dashboard charts |
| Rich Text | Quill | 2.0+ | News editor |
| Build | Vite | 8.0+ | Build tool |
| Backend | Spring Boot | 2.7.x | Application framework |
| ORM | MyBatis-Plus | 3.5+ | Database ORM |
| Security | Spring Security + JWT | - | Authentication/Authorization |
| API Docs | SpringDoc OpenAPI | 1.7+ | Swagger UI |
| Cache | Redis + Spring Cache | 7.x | Data caching |
| DB | MySQL | 8.0 | Primary database |

## Database Design

10 tables supporting RBAC permission model:

```
tb_user ──┐                    ┌── tb_news
           │                    │
tb_user_role ──┐                │
                ├── tb_role ── tb_role_permission ── tb_permission
                │
tb_comment ─────┘          tb_category    tb_media    tb_audit_log
```

### Key Tables:
- **tb_user**: User accounts with bcrypt passwords
- **tb_role**: Role definitions (super_admin, editor, viewer)
- **tb_permission**: Permission codes (e.g., `news:create`, `user:delete`)
- **tb_user_role / tb_role_permission**: Many-to-many associations
- **tb_news**: News articles with status workflow
- **tb_category**: Tree-structured categories
- **tb_comment**: Nested comments with moderation
- **tb_audit_log**: Full operation audit trail
- **tb_media**: Uploaded file metadata

## RBAC Permission Model

```
User (tb_user)
  │
  ├── UserRole ─── Role (tb_role)
  │                   │
  │                   └── RolePermission ─── Permission (tb_permission)
  │                                              │
  │                    Frontend: v-permission ────┘
  │                    Backend: @PreAuthorize ────┘
```

Permission codes control to button level:
- `news:page`, `news:create`, `news:update`, `news:delete`, `news:approve`, `news:publish`
- `category:page`, `category:create`, `category:update`, `category:delete`
- `user:page`, `user:create`, `user:update`, `user:delete`
- `role:page`, `role:create`, `role:update`, `role:delete`, `role:assign_perm`
- `comment:page`, `comment:approve`, `comment:delete`
- `audit:page`

## News Status Workflow

```
  draft ──submit──▶ pending ──approve──▶ approved ──publish──▶ published
    ▲                   │                     │                    │
    │                   └──reject──▶ rejected ◀──unpublish─────────┘
    │                                     │
    └─────────────────────────────────────┘
          (can re-submit after rejection)
```

## Security Architecture

### Authentication Flow
```
1. POST /api/auth/login (username + password)
2. Server validates → Returns JWT (access + refresh)
3. Frontend stores in localStorage
4. Axios interceptor appends "Authorization: Bearer <token>" to all requests
5. JwtAuthenticationFilter validates token on every request
```

### Authorization
- Backend: `@PreAuthorize("hasAuthority('news:delete')")` method-level
- Frontend: `v-permission="'news:delete'"` directive hides/shows elements
- Router: `meta.permission` + `beforeEach` guard

### Security Measures
- BCrypt password hashing
- JWT with expiration + refresh token rotation
- CORS whitelist configuration
- Jackson XSS deserialization filtering
- MyBatis parameterized queries (SQL injection prevention)
- File upload type/size validation
- Rate limiting via Redis (token bucket)

## Multi-Layer Test Architecture

```
tests/
├── common/          ← Shared utilities (HttpClient, DBHelper, data_generator)
├── api/             ← API automation (requests + pytest)
│   └── modules/     ← Business-specific API clients
├── ui_playwright/   ← Modern UI automation
│   └── pages/       ← Page Object Model
├── ui_selenium/     ← Classic UI automation
│   └── pages/       ← Page Object Model
├── performance/     ← Locust + JMeter
├── security/        ← ZAP + Python scripts
└── test_data/       ← Test data management
```

## Deployment Architecture (Docker Compose)

```
┌─────────────────────────────────────────┐
│              Docker Host                 │
│  ┌──────────────────────────────────┐   │
│  │ news-nginx (:80)                 │   │
│  │ Nginx serving Vue SPA + proxying │   │
│  └──────────┬───────────────────────┘   │
│             │                            │
│  ┌──────────▼───────────────────────┐   │
│  │ news-backend (:8088)             │   │
│  │ Spring Boot JAR                  │   │
│  └──┬──────────────────┬───────────┘   │
│     │                  │                │
│  ┌──▼──────────┐  ┌───▼───────────┐   │
│  │ news-mysql   │  │ news-redis    │   │
│  │ MySQL 8.0    │  │ Redis 7       │   │
│  └──────────────┘  └───────────────┘   │
└─────────────────────────────────────────┘
```

## CI/CD Pipeline

```
PR → main
  ├── Backend Lint (Checkstyle)
  ├── Backend Unit Tests (JUnit 5 + H2)
  ├── Backend Integration Tests (Testcontainers)
  ├── Code Coverage Check (JaCoCo)
  ├── Frontend Lint (ESLint)
  ├── Frontend Unit Tests (Vitest)
  ├── Python API Tests
  ├── Playwright UI Tests
  ├── Selenium UI Tests
  ├── OWASP Dependency Check
  └── Allure Report → GitHub Pages

Tag v* → main
  ├── Build JAR + dist/
  ├── Build Docker images
  ├── Push to GHCR
  └── Deploy to test server
```
