package com.example.news.testutil;

import com.example.news.entity.*;
import com.example.news.dto.*;

import java.time.LocalDateTime;

public final class TestDataBuilder {

    public static User createUser(Long id, String username, String password, String nickname, Integer status) {
        User u = new User();
        u.setId(id);
        u.setUsername(username);
        u.setPassword(password);
        u.setNickname(nickname);
        u.setEmail(username + "@example.com");
        u.setPhone("13800000000");
        u.setAvatar(null);
        u.setStatus(status != null ? status : 1);
        u.setCreateTime(LocalDateTime.now());
        u.setUpdateTime(LocalDateTime.now());
        return u;
    }

    public static News createNews(Long id, String title, String status, Long authorId, Long categoryId) {
        News n = new News();
        n.setId(id);
        n.setTitle(title);
        n.setContent("<p>Test content for " + title + "</p>");
        n.setSummary("Summary for " + title);
        n.setCoverUrl(null);
        n.setCategoryId(categoryId);
        n.setAuthorId(authorId);
        n.setStatus(status);
        n.setRejectReason(null);
        n.setViewCount(0L);
        n.setIsTop(0);
        n.setPublishTime(null);
        n.setCreateTime(LocalDateTime.now());
        n.setUpdateTime(LocalDateTime.now());
        return n;
    }

    public static Category createCategory(Long id, String name, Long parentId, Integer sortOrder, Integer status) {
        Category c = new Category();
        c.setId(id);
        c.setName(name);
        c.setDescription("Description for " + name);
        c.setParentId(parentId != null ? parentId : 0L);
        c.setSortOrder(sortOrder != null ? sortOrder : 0);
        c.setStatus(status != null ? status : 1);
        c.setCreateTime(LocalDateTime.now());
        return c;
    }

    public static Comment createComment(Long id, Long newsId, Long userId, String content, Integer status) {
        Comment c = new Comment();
        c.setId(id);
        c.setNewsId(newsId);
        c.setUserId(userId);
        c.setContent(content);
        c.setParentId(0L);
        c.setStatus(status != null ? status : 1);
        c.setCreateTime(LocalDateTime.now());
        return c;
    }

    public static Role createRole(Long id, String roleName, String roleCode, Integer status) {
        Role r = new Role();
        r.setId(id);
        r.setRoleName(roleName);
        r.setRoleCode(roleCode);
        r.setDescription("Description for " + roleName);
        r.setStatus(status != null ? status : 1);
        r.setCreateTime(LocalDateTime.now());
        return r;
    }

    public static AuditLog createAuditLog(Long id, Long userId, String username, String module, String action) {
        AuditLog log = new AuditLog();
        log.setId(id);
        log.setUserId(userId);
        log.setUsername(username);
        log.setModule(module);
        log.setAction(action);
        log.setIp("127.0.0.1");
        log.setUserAgent("Mozilla/5.0");
        log.setCostTime(100L);
        log.setCreateTime(LocalDateTime.now());
        return log;
    }

    public static NewsCreateRequest createNewsRequest(String title, String status, Long categoryId) {
        NewsCreateRequest req = new NewsCreateRequest();
        req.setTitle(title);
        req.setContent("<p>Content</p>");
        req.setSummary("Summary");
        req.setCategoryId(categoryId);
        req.setStatus(status);
        return req;
    }
}
