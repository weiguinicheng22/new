# News Management System v2.0

前后端分离的新闻管理系统，内建 **500+ 自动化测试用例** 的多层测试体系。适用于 **SDET（测试开发工程师）** 面试项目展示。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 (Composition API) + Element Plus + Pinia + Vite |
| 后端 | Spring Boot 2.7 + MyBatis-Plus + Spring Security + JWT |
| 数据库 | MySQL 8.0 + Redis 7 |
| 测试 | JUnit 5 + Mockito + Testcontainers + Vitest + pytest + Playwright + Selenium + Locust |
| 部署 | Docker Compose + Nginx |

## 快速开始

```bash
# 1. 启动后端
cd backend
mvn spring-boot:run

# 2. 启动前端
cd frontend
npm install
npm run dev

# 3. 访问
# 前端: http://localhost:5173
# Swagger: http://localhost:8088/swagger-ui.html
# 预置账号: admin / editor / viewer  密码: admin123
```

### Docker Compose 一键部署

```bash
docker compose -f docker/docker-compose.yml up -d
# 访问 http://localhost
```

## 功能模块

- **用户认证**: 登录/登出、JWT Token、验证码
- **用户管理**: CRUD、角色分配、状态启停
- **角色权限**: RBAC 权限树、按钮级权限控制
- **新闻管理**: CRUD、富文本编辑、审核流 (草稿→待审→通过/驳回→发布)
- **分类管理**: 树形分类、排序
- **评论管理**: 评论审核、嵌套回复
- **数据面板**: 统计卡片 + ECharts 图表
- **操作日志**: 全量审计、多维度筛选

## 测试体系 (500+ 自动化用例)

```
           /\
          /  \              安全测试
         /    \             OWASP ZAP + Python
        /------\
       /        \           UI 自动化
      /          \         Playwright 110+ | Selenium 80+
     /------------\
    /              \       API 自动化
   /                \     pytest + requests 100+
  /------------------\
 /                    \   集成测试 + 单元测试
/                      \  Java 160+ | Frontend 21
────────────────────────
```

### 运行测试

```bash
# Java 后端测试 (134 tests)
cd backend && mvn test

# 前端单元测试 (21 tests)
cd frontend && npx vitest run

# Python API 自动化 (62 tests)
pip install -r tests/requirements.txt
pytest tests/api/ -v -n auto

# Python UI Playwright (110+ tests)
python -m playwright install chromium
pytest tests/ui_playwright/ -v --browser=chromium

# Python UI Selenium (80+ tests)
pytest tests/ui_selenium/ -v --browser=chrome --headless

# 性能测试
locust -f tests/performance/locustfile.py --headless -u 10 -t 2m

# 安全测试
bash tests/security/zap_scan.sh http://localhost:8088
python tests/security/security_test_cases.py -v
```

## 项目结构

```
news-system-v2/
├── frontend/                    # Vue 3 前端
├── backend/                     # Spring Boot 后端
├── tests/                       # Python 测试框架 (SDET 核心产出)
│   ├── common/                   # 公共层
│   ├── api/                      # API 自动化
│   ├── ui_playwright/            # Playwright UI 自动化
│   ├── ui_selenium/              # Selenium UI 自动化
│   ├── performance/              # 性能测试
│   └── security/                 # 安全测试
├── docker/                      # Docker 部署配置
├── .github/workflows/           # CI/CD 流水线
│   ├── ci.yml                    # PR 质量门禁
│   └── cd.yml                    # Tag 自动构建部署
└── docs/                        # 文档
    ├── API.md                    # API 接口文档
    ├── TEST_STRATEGY.md          # 测试策略
    ├── RESUME_POINTS.md          # 简历话术
    └── ARCHITECTURE.md           # 架构设计
```

## 文档

- [API 接口文档](docs/API.md)
- [测试策略文档](docs/TEST_STRATEGY.md)
- [架构设计文档](docs/ARCHITECTURE.md)
- [简历话术](docs/RESUME_POINTS.md)

## CI/CD

PR 提交自动触发质量门禁 (11 个并行 Job):
- 代码规范检查 (ESLint + Checkstyle)
- 后端单元测试 (JUnit 5 + H2)
- 后端集成测试 (Testcontainers + MySQL)
- 前端单元测试 (Vitest)
- 代码覆盖率 (JaCoCo + c8)
- Python API 自动化测试
- Python UI Playwright 测试
- Python UI Selenium 测试
- 安全依赖扫描 (OWASP Dependency Check)
- Allure 聚合报告

## 许可

MIT
