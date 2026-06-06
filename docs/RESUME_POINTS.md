# Resume Talking Points — SDET Project

## Project Overview

**News Management System v2.0** — 从零构建的前后端分离新闻管理系统，内建 **500+ 自动化测试用例**的多层测试体系，展示测试开发工程师全栈能力。

---

## 项目话术 (60秒版本)

> 独立设计并实现了一个前后端分离的新闻管理系统，技术栈为 Vue 3 + Spring Boot + MyBatis-Plus + MySQL。核心展示点是从零搭建了一套 **500+自动化测试用例** 的 6 层测试体系：
> - **Java 单元测试 134 例** (JUnit 5 + Mockito + H2)，覆盖 Service 层和 Mapper 层
> - **Python API 自动化框架 62 例** (pytest + requests + Allure)，包含多角色登录态管理、自研 HttpClient 封装、JSON Schema 契约校验
> - **Python UI Playwright 框架 110+ 例**，基于 Page Object Model，覆盖登录/新闻 CRUD/权限可视化/安全测试(XSS/SQLi/IDOR)，支持多浏览器并行和 Trace 回溯
> - **Python UI Selenium 框架 80+ 例**，展示显式等待、Selenium Grid、JsExecutor 等高级能力，与 Playwright 形成互补对比
> - **CI/CD 集成**：GitHub Actions 质量门禁，所有 Python 测试 Job 纳入 PR 检查，Allure 聚合报告发布到 GitHub Pages
> - **性能测试** (Locust 三档压力 + JMeter) + **安全测试** (OWASP ZAP + Python 安全脚本)
>
> 整体架构使用 Docker Compose 一键部署，前后端分离+RABC 权限控制+API 文档(Swagger)+操作审计。

---

## 面试技能点拆解

### 1. 测试框架设计能力
- **自研 API 测试框架**: 封装 `HttpClient`（重试+日志+Token管理）、`DBHelper`（数据准备/清理）、`data_generator`（Faker 中文工厂）
- **BaseAPIClient 继承体系**: 6 个业务模块 Client，统一的请求/响应日志和错误处理
- **双 UI 框架对比**: Playwright vs Selenium — 能根据场景选型，而非只会一种工具
  - Playwright: auto-wait, network interception, trace viewer, API testing 混合
  - Selenium: 显式等待, ActionsChains, Selenium Grid, Vue SPA 适配

### 2. 测试策略思维
- **测试金字塔落地**: 单元 → 集成 → API → UI → 性能 → 安全，6层覆盖
- **API 契约测试**: 统一响应格式 `{code, message, data}` + 分页规范 + 错误码标准
- **RBAC 权限可视化测试**: 3 种角色 (viewer/editor/super_admin) × 前端 `v-permission` 指令 × 后端 `@PreAuthorize` 双重验证
- **安全测试自动化**: XSS/SQLi/CSRF/IDOR/JWT 伪造/文件上传绕过 — 20+ 用例脚本化

### 3. CI/CD 与 DevOps
- **PR 质量门禁**: 11 个并行 Job（Lint + 单元 + 集成 + 覆盖 + API + Playwright + Selenium + 依赖扫描）
- **Nightly 全量**: 多浏览器 + 性能冒烟 + ZAP 安全扫描
- **Docker Compose**: MySQL + Redis + App + Nginx 一键部署

### 4. 前后端开发基础
- **Vue 3 Composition API + Element Plus + Pinia + Vite**
- **Spring Boot + MyBatis-Plus + Spring Security + JWT + Redis**
- **RBAC 权限模型**: 用户→角色→权限，按钮级控制

---

## 常见面试问题 & 回答要点

### Q: 为什么同时保留 Playwright 和 Selenium 两套 UI 框架？
> Playwright 是现代应用的首选 — auto-wait 机制、WebSocket 单连接更快、Trace Viewer 可视化调试、支持 API 与 UI 混合测试。Selenium 覆盖面更广 — 支持更多浏览器（特别是 Safari）、企业遗留系统大量使用、Selenium Grid 分布式执行成熟、招聘市场覆盖率最高。两个都掌握说明候选人能根据项目场景选型，不是工具绑定型思维。

### Q: API 测试框架和 Postman 有什么区别？
> Postman 适合手工调试和简单集合运行。我搭建的 pytest 框架优势在于：代码化可版本控制、支持参数化和数据驱动、Allure 报告自动聚合趋势、多角色 fixture 复用、可集成到 CI/CD 无人值守运行、通过自定义 BaseAPIClient 封装了重试逻辑和请求/响应日志。

### Q: 如何保证测试的稳定性和可维护性？
> 1. Page Object Model 隔离页面变化
> 2. 独立测试数据生成（Faker + test_ 前缀清理）
> 3. 失败自动截图 + Allure 附件
> 4. 重试机制（requests urllib3 Retry + pytest-rerunfailures）
> 5. 数据库直连做数据准备/清理，不依赖 UI 操作

### Q: 如何衡量测试覆盖率？
> - Java: JaCoCo 行覆盖 ≥ 75%，分支覆盖 ≥ 65%
> - 前端: c8/Vitest 行覆盖 ≥ 70%
> - API 契约覆盖: 100% 端点有 contract 校验
> - 功能覆盖矩阵: 每个模块有对应的自动化测试

### Q: 这套测试体系的实际价值？
> 1. PR 合入前自动运行全量测试，拦截 90% 以上回归缺陷
> 2. Nightly 构建发现性能劣化和安全漏洞
> 3. 新人接手时，测试用例即文档
> 4. Allure 趋势报告可追踪质量变化

---

## 技术亮点清单 (适用于简历 Bullet Points)

- 从零搭建 **6 层测试体系**，总计 **500+ 自动化用例**，覆盖单元/集成/API/UI/性能/安全
- 自研 Python API 自动化框架：封装 HttpClient（重试/日志/Token管理）、DBHelper、Faker 数据工厂、JSON Schema 契约校验
- 搭建双 UI 自动化框架（Playwright 110+ 例 + Selenium 80+ 例），基于 POM 设计模式，支持多浏览器/多角色/RBAC 权限可视化/安全测试
- GitHub Actions CI/CD 质量门禁：11 个并行 Job，Python 测试全量纳入 PR 检查，Allure 报告自动发布
- Docker Compose 一键部署：MySQL + Redis + Spring Boot + Vue 3 + Nginx
- 前后端分离架构 + RBAC 权限控制（按钮级）+ JWT 认证 + Swagger API 文档 + 操作审计
