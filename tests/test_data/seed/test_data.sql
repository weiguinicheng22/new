-- Seed test data for deterministic test environments
-- These are minimal records used for test setup.

-- Default test roles
INSERT IGNORE INTO tb_role (id, role_name, role_code, description, status) VALUES
(1, '超级管理员', 'super_admin', '系统超级管理员，拥有所有权限', 1),
(2, '编辑', 'editor', '内容编辑，可管理新闻和评论', 1),
(3, '只读用户', 'viewer', '只读权限，仅可查看', 1);

-- Default test users (password: admin123, bcrypt encoded)
INSERT IGNORE INTO tb_user (id, username, password, nickname, email, status) VALUES
(1, 'admin', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iAt6Z5Eh', '管理员', 'admin@example.com', 1),
(2, 'editor', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iAt6Z5Eh', '编辑员', 'editor@example.com', 1),
(3, 'viewer', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iAt6Z5Eh', '浏览者', 'viewer@example.com', 1);

-- User-Role assignments
INSERT IGNORE INTO tb_user_role (user_id, role_id) VALUES
(1, 1),
(2, 2),
(3, 3);

-- Default categories
INSERT IGNORE INTO tb_category (id, name, description, sort_order, status) VALUES
(1, '科技', '科技新闻与资讯', 1, 1),
(2, '体育', '体育赛事报道', 2, 1),
(3, '娱乐', '娱乐八卦新闻', 3, 1),
(4, '财经', '财经金融资讯', 4, 1),
(5, '教育', '教育行业动态', 5, 1);

-- Sample test news
INSERT IGNORE INTO tb_news (id, title, content, summary, category_id, author_id, status, view_count, is_top) VALUES
(1, '测试新闻：AI技术最新突破', '<p>人工智能技术在2024年取得了显著进展...</p>', 'AI测试新闻摘要', 1, 1, 'published', 1234, 1),
(2, '测试新闻：体育赛事精彩回顾', '<p>本周体育赛事精彩纷呈...</p>', '体育测试新闻摘要', 2, 2, 'approved', 567, 0),
(3, '测试新闻：娱乐行业新动态', '<p>娱乐圈最新消息...</p>', '娱乐测试新闻摘要', 3, 2, 'pending', 89, 0);
