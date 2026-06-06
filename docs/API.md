# News Management System — API Documentation

> Base URL: `http://localhost:8088`  
> Content-Type: `application/json;charset=UTF-8`  
> Auth: Bearer JWT Token (except login/register/captcha)

---

## 1. Authentication — `/api/auth`

### 1.1 Login
```
POST /api/auth/login
```

**Request:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response (200):**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "eyJhbG...",
    "refreshToken": "eyJhbG...",
    "expire": 7200,
    "user": {
      "id": 1,
      "username": "admin",
      "nickname": "管理员",
      "roles": ["super_admin"],
      "permissions": ["news:create", "news:delete", ...]
    }
  }
}
```

### 1.2 Register
```
POST /api/auth/register
```
```json
{ "username": "newuser", "password": "pass123", "nickname": "New User" }
```

### 1.3 Refresh Token
```
POST /api/auth/refresh
```
```json
{ "refreshToken": "eyJhbG..." }
```

### 1.4 Get Current User
```
GET /api/auth/me
Authorization: Bearer <token>
```

### 1.5 Change Password
```
PUT /api/auth/password
```
```json
{ "oldPassword": "admin123", "newPassword": "newpass456" }
```

### 1.6 Logout
```
POST /api/auth/logout
Authorization: Bearer <token>
```

### 1.7 Captcha
```
GET /api/auth/captcha
```

---

## 2. News Management — `/api/news`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/news` | `news:page` | Paginated list (keyword, status, categoryId, page, pageSize) |
| GET | `/api/news/{id}` | `news:page` | News detail |
| POST | `/api/news` | `news:create` | Create news |
| PUT | `/api/news/{id}` | `news:update` | Update news |
| DELETE | `/api/news/{id}` | `news:delete` | Delete news |
| PUT | `/api/news/{id}/submit` | `news:update` | Submit for review |
| PUT | `/api/news/{id}/approve` | `news:approve` | Approve |
| PUT | `/api/news/{id}/reject` | `news:approve` | Reject |
| PUT | `/api/news/{id}/publish` | `news:publish` | Publish |
| PUT | `/api/news/{id}/unpublish` | `news:publish` | Unpublish |

**Create News Request:**
```json
{
  "title": "新闻标题",
  "content": "<p>HTML内容</p>",
  "summary": "摘要",
  "coverUrl": "/upload/2024/01/img.jpg",
  "categoryId": 1,
  "status": "draft"
}
```

**Status Flow:** `draft` → submit → `pending` → approve → `approved` → publish → `published`

---

## 3. Category Management — `/api/categories`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/categories` | `category:page` | Paginated list |
| GET | `/api/categories/all` | Public | All enabled categories (supports `?tree=true`) |
| GET | `/api/categories/{id}` | `category:page` | Category detail |
| POST | `/api/categories` | `category:create` | Create category |
| PUT | `/api/categories/{id}` | `category:update` | Update category |
| DELETE | `/api/categories/{id}` | `category:delete` | Delete category |

---

## 4. User Management — `/api/users`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/users` | `user:page` | Paginated list |
| GET | `/api/users/{id}` | `user:page` | User detail |
| POST | `/api/users` | `user:create` | Create user |
| PUT | `/api/users/{id}` | `user:update` | Update user |
| DELETE | `/api/users/{id}` | `user:delete` | Delete user |

---

## 5. Role Management — `/api/roles`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/roles` | `role:page` | Paginated list |
| GET | `/api/roles/all` | `role:page` | All roles |
| GET | `/api/roles/{id}` | `role:page` | Role detail |
| POST | `/api/roles` | `role:create` | Create role |
| PUT | `/api/roles/{id}` | `role:update` | Update role |
| DELETE | `/api/roles/{id}` | `role:delete` | Delete role |

---

## 6. Permissions — `/api/permissions`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/permissions/tree` | `role:page` | Permission tree |
| GET | `/api/permissions/role/{roleId}` | `role:page` | Role permissions |

---

## 7. Comments — `/api/comments`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/comments` | `comment:page` | Paginated list |
| POST | `/api/comments` | Auth required | Create comment |
| PUT | `/api/comments/{id}/approve` | `comment:approve` | Approve |
| DELETE | `/api/comments/{id}` | `comment:delete` | Delete |

---

## 8. Dashboard — `/api/dashboard`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/dashboard/stats` | Auth required | Dashboard statistics |

---

## 9. Audit Logs — `/api/audit-logs`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| GET | `/api/audit-logs` | `audit:page` | Paginated audit logs |

---

## 10. File Upload — `/api/upload`

| Method | Path | Permission | Description |
|--------|------|------------|-------------|
| POST | `/api/upload/image` | Auth required | Upload image (jpg/png/gif/webp, max 10MB) |

**Response:**
```json
{ "code": 200, "data": { "url": "/upload/2024/01/abc.jpg", "id": 1, "name": "abc.jpg" } }
```

---

## Unified Response Format

**Success:**
```json
{ "code": 200, "message": "success", "data": { ... } }
```

**Paginated:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [...],
    "total": 100,
    "page": 1,
    "pageSize": 10,
    "pages": 10
  }
}
```

**Error:**
```json
{
  "code": 401,
  "message": "TOKEN_EXPIRED",
  "data": null,
  "timestamp": "2024-01-15T10:30:00"
}
```

## Error Codes

| Code | Constant | Description |
|------|----------|-------------|
| 400 | `PARAM_INVALID` | Invalid parameters |
| 401 | `TOKEN_EXPIRED` | JWT token expired |
| 401 | `TOKEN_INVALID` | Invalid JWT token |
| 401 | `AUTH_INVALID_CREDENTIALS` | Wrong username/password |
| 403 | `FORBIDDEN` | Insufficient permissions |
| 404 | `NOT_FOUND` | Resource not found |
| 409 | `DUPLICATE` | Duplicate resource |
| 500 | `INTERNAL_ERROR` | Server error |
