-- ============================================
-- News Management System - Database Schema
-- ============================================

CREATE DATABASE IF NOT EXISTS news_system
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE news_system;

-- ============================================
-- 用户表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_user (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(256) NOT NULL COMMENT '密码(BCrypt)',
    nickname VARCHAR(50) COMMENT '昵称',
    email VARCHAR(100) COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    avatar VARCHAR(255) COMMENT '头像URL',
    status TINYINT DEFAULT 1 COMMENT '状态 1启用 0禁用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted TINYINT DEFAULT 0 COMMENT '逻辑删除'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============================================
-- 角色表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_role (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL COMMENT '角色名称',
    role_code VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
    description VARCHAR(255) COMMENT '角色描述',
    status TINYINT DEFAULT 1 COMMENT '状态 1启用 0禁用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

-- ============================================
-- 权限表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_permission (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    perm_name VARCHAR(50) NOT NULL COMMENT '权限名称',
    perm_code VARCHAR(100) NOT NULL UNIQUE COMMENT '权限编码(如 news:create)',
    perm_type VARCHAR(20) DEFAULT 'button' COMMENT '权限类型 menu/button/api',
    parent_id BIGINT DEFAULT 0 COMMENT '父权限ID',
    path VARCHAR(200) COMMENT '路由路径/API路径',
    sort_order INT DEFAULT 0 COMMENT '排序',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='权限表';

-- ============================================
-- 用户角色关联表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_user_role (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL,
    UNIQUE KEY uk_user_role (user_id, role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户角色关联表';

-- ============================================
-- 角色权限关联表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_role_permission (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    role_id BIGINT NOT NULL,
    permission_id BIGINT NOT NULL,
    UNIQUE KEY uk_role_perm (role_id, permission_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色权限关联表';

-- ============================================
-- 新闻分类表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_category (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL COMMENT '分类名称',
    description VARCHAR(255) COMMENT '分类描述',
    parent_id BIGINT DEFAULT 0 COMMENT '父分类ID(支持树形)',
    sort_order INT DEFAULT 0 COMMENT '排序',
    status TINYINT DEFAULT 1 COMMENT '状态 1启用 0禁用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='新闻分类表';

-- ============================================
-- 新闻表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_news (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL COMMENT '标题',
    content LONGTEXT COMMENT '内容(富文本HTML)',
    summary VARCHAR(500) COMMENT '摘要',
    cover_url VARCHAR(255) COMMENT '封面图URL',
    category_id BIGINT COMMENT '分类ID',
    author_id BIGINT NOT NULL COMMENT '作者ID(用户ID)',
    status VARCHAR(20) DEFAULT 'draft' COMMENT '状态: draft/pending/approved/rejected/published',
    reject_reason VARCHAR(500) COMMENT '驳回原因',
    view_count BIGINT DEFAULT 0 COMMENT '浏览量',
    is_top TINYINT DEFAULT 0 COMMENT '是否置顶',
    publish_time DATETIME COMMENT '发布时间',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0,
    INDEX idx_category (category_id),
    INDEX idx_author (author_id),
    INDEX idx_status (status),
    INDEX idx_publish_time (publish_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='新闻表';

-- ============================================
-- 评论表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_comment (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    news_id BIGINT NOT NULL COMMENT '新闻ID',
    user_id BIGINT NOT NULL COMMENT '评论用户ID',
    content TEXT NOT NULL COMMENT '评论内容',
    parent_id BIGINT DEFAULT 0 COMMENT '父评论ID(支持回复)',
    status TINYINT DEFAULT 1 COMMENT '状态 1通过 0待审 -1拒绝',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0,
    INDEX idx_news (news_id),
    INDEX idx_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表';

-- ============================================
-- 操作日志表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_audit_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT COMMENT '操作人ID',
    username VARCHAR(50) COMMENT '操作人用户名',
    module VARCHAR(50) COMMENT '操作模块',
    action VARCHAR(50) COMMENT '操作类型(CREATE/UPDATE/DELETE/LOGIN等)',
    target_type VARCHAR(50) COMMENT '目标类型',
    target_id BIGINT COMMENT '目标ID',
    request_params TEXT COMMENT '请求参数(JSON)',
    response_result TEXT COMMENT '响应结果(JSON)',
    ip VARCHAR(45) COMMENT 'IP地址',
    user_agent VARCHAR(500) COMMENT '浏览器UA',
    cost_time BIGINT COMMENT '耗时(ms)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_module (module),
    INDEX idx_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='操作日志表';

-- ============================================
-- 文件表
-- ============================================
CREATE TABLE IF NOT EXISTS tb_media (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    file_path VARCHAR(500) NOT NULL COMMENT '存储路径',
    file_size BIGINT COMMENT '文件大小(字节)',
    file_type VARCHAR(100) COMMENT 'MIME类型',
    upload_user_id BIGINT COMMENT '上传用户ID',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted TINYINT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件表';

-- ============================================
-- 种子数据
-- ============================================

-- 密码明文: admin123, BCrypt加密
INSERT INTO tb_user (username, password, nickname, email, status) VALUES
('admin', '$2b$10$OkBCRvGtPo1B.7vVqkd6f.v665KRlpaHJNSkO4cx9m99.fAhTSBCy', '超级管理员', 'admin@news.com', 1),
('editor', '$2b$10$OkBCRvGtPo1B.7vVqkd6f.v665KRlpaHJNSkO4cx9m99.fAhTSBCy', '新闻编辑', 'editor@news.com', 1),
('viewer', '$2b$10$OkBCRvGtPo1B.7vVqkd6f.v665KRlpaHJNSkO4cx9m99.fAhTSBCy', '只读用户', 'viewer@news.com', 1);

INSERT INTO tb_role (role_name, role_code, description) VALUES
('超级管理员', 'super_admin', '拥有所有权限'),
('编辑', 'editor', '可管理新闻和评论'),
('只读用户', 'viewer', '只能查看');

-- 分配角色: admin -> super_admin, editor -> editor, viewer -> viewer
INSERT INTO tb_user_role (user_id, role_id) VALUES (1, 1), (2, 2), (3, 3);

-- 权限数据
INSERT INTO tb_permission (perm_name, perm_code, perm_type, parent_id, sort_order) VALUES
-- 菜单权限
('系统管理', 'system', 'menu', 0, 1),
('用户管理', 'user:page', 'menu', 1, 1),
('角色管理', 'role:page', 'menu', 1, 2),
('新闻管理', 'news:page', 'menu', 0, 2),
('分类管理', 'category:page', 'menu', 0, 3),
('评论管理', 'comment:page', 'menu', 0, 4),
('操作日志', 'audit:page', 'menu', 0, 5),
-- 用户操作权限
('创建用户', 'user:create', 'button', 2, 1),
('编辑用户', 'user:update', 'button', 2, 2),
('删除用户', 'user:delete', 'button', 2, 3),
('分配角色', 'user:assign_role', 'button', 2, 4),
-- 角色操作权限
('创建角色', 'role:create', 'button', 3, 1),
('编辑角色', 'role:update', 'button', 3, 2),
('删除角色', 'role:delete', 'button', 3, 3),
('配置权限', 'role:assign_perm', 'button', 3, 4),
-- 新闻操作权限
('创建新闻', 'news:create', 'button', 4, 1),
('编辑新闻', 'news:update', 'button', 4, 2),
('删除新闻', 'news:delete', 'button', 4, 3),
('审核新闻', 'news:approve', 'button', 4, 4),
('发布新闻', 'news:publish', 'button', 4, 5),
-- 分类操作权限
('创建分类', 'category:create', 'button', 5, 1),
('编辑分类', 'category:update', 'button', 5, 2),
('删除分类', 'category:delete', 'button', 5, 3),
-- 评论操作权限
('审核评论', 'comment:approve', 'button', 6, 1),
('删除评论', 'comment:delete', 'button', 6, 2);

-- 超级管理员拥有所有权限
INSERT INTO tb_role_permission (role_id, permission_id)
SELECT 1, id FROM tb_permission;

-- 编辑拥有新闻和评论相关权限
INSERT INTO tb_role_permission (role_id, permission_id)
SELECT 2, id FROM tb_permission WHERE perm_code IN (
    'news:page', 'news:create', 'news:update', 'news:delete',
    'comment:page', 'comment:approve', 'comment:delete',
    'category:page'
);

-- 只读用户只有查看权限
INSERT INTO tb_role_permission (role_id, permission_id)
SELECT 3, id FROM tb_permission WHERE perm_code IN (
    'news:page', 'comment:page', 'category:page'
);

-- 初始分类
INSERT INTO tb_category (name, description, sort_order) VALUES
('科技', '科技类新闻', 1),
('财经', '财经类新闻', 2),
('体育', '体育类新闻', 3),
('娱乐', '娱乐类新闻', 4),
('教育', '教育类新闻', 5);
