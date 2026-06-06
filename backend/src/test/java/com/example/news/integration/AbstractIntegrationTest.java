package com.example.news.integration;

import com.example.news.entity.Category;
import com.example.news.entity.Permission;
import com.example.news.entity.Role;
import com.example.news.entity.User;
import com.example.news.mapper.CategoryMapper;
import com.example.news.mapper.PermissionMapper;
import com.example.news.mapper.RoleMapper;
import com.example.news.mapper.UserMapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureMockMvc
@ActiveProfiles("test")
public abstract class AbstractIntegrationTest {

    @LocalServerPort
    protected int port;

    @Autowired
    protected MockMvc mockMvc;

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private RoleMapper roleMapper;

    @Autowired
    private PermissionMapper permissionMapper;

    @Autowired
    private CategoryMapper categoryMapper;

    @Autowired
    private PasswordEncoder passwordEncoder;

    protected String adminToken;
    protected String editorToken;
    protected String viewerToken;
    private static boolean dataInitialized = false;

    @BeforeEach
    void setUpAuth() throws Exception {
        if (!dataInitialized) {
            initSeedData();
            dataInitialized = true;
        }

        if (adminToken == null) {
            adminToken = login("admin", "admin123");
            editorToken = login("editor", "admin123");
            viewerToken = login("viewer", "admin123");
        }
    }

    private String login(String username, String password) throws Exception {
        String body = String.format("{\"username\":\"%s\",\"password\":\"%s\"}", username, password);
        String response = mockMvc.perform(post("/api/auth/login")
                        .contentType("application/json")
                        .content(body))
                .andExpect(status().isOk())
                .andReturn()
                .getResponse()
                .getContentAsString();
        return new ObjectMapper().readTree(response).get("data").get("token").asText();
    }

    private void initSeedData() {
        // ── Roles ────────────────────────────────────────────────
        Role superAdmin = createRole("超级管理员", "super_admin", "拥有所有权限");
        Role editor = createRole("编辑", "editor", "可管理新闻和评论");
        Role viewer = createRole("只读用户", "viewer", "只能查看");

        // ── Permissions ──────────────────────────────────────────
        long p = 1;
        createPermission("系统管理", "system", "menu");
        long userPage = createPermission("用户管理", "user:page", "menu");
        long rolePage = createPermission("角色管理", "role:page", "menu");
        long newsPage = createPermission("新闻管理", "news:page", "menu");
        long catPage = createPermission("分类管理", "category:page", "menu");
        long commentPage = createPermission("评论管理", "comment:page", "menu");
        createPermission("操作日志", "audit:page", "menu");
        createPermission("创建用户", "user:create", "button");
        createPermission("编辑用户", "user:update", "button");
        createPermission("删除用户", "user:delete", "button");
        createPermission("创建角色", "role:create", "button");
        createPermission("编辑角色", "role:update", "button");
        createPermission("删除角色", "role:delete", "button");
        createPermission("配置权限", "role:assign_perm", "button");
        long newsCreate = createPermission("创建新闻", "news:create", "button");
        long newsUpdate = createPermission("编辑新闻", "news:update", "button");
        long newsDelete = createPermission("删除新闻", "news:delete", "button");
        long newsApprove = createPermission("审核新闻", "news:approve", "button");
        long newsPublish = createPermission("发布新闻", "news:publish", "button");
        createPermission("创建分类", "category:create", "button");
        createPermission("编辑分类", "category:update", "button");
        createPermission("删除分类", "category:delete", "button");
        long commentApprove = createPermission("审核评论", "comment:approve", "button");
        long commentDelete = createPermission("删除评论", "comment:delete", "button");

        // ── Role-Permission mappings ─────────────────────────────
        // super_admin: all permissions (ids 1..24)
        for (long permId = 1; permId <= 24; permId++) {
            roleMapper.insertRolePermission(superAdmin.getId(), permId);
        }
        // editor: news + comment page & actions + category page
        roleMapper.insertRolePermission(editor.getId(), newsPage);
        roleMapper.insertRolePermission(editor.getId(), newsCreate);
        roleMapper.insertRolePermission(editor.getId(), newsUpdate);
        roleMapper.insertRolePermission(editor.getId(), newsDelete);
        roleMapper.insertRolePermission(editor.getId(), commentPage);
        roleMapper.insertRolePermission(editor.getId(), commentApprove);
        roleMapper.insertRolePermission(editor.getId(), commentDelete);
        roleMapper.insertRolePermission(editor.getId(), catPage);
        // viewer: page-only
        roleMapper.insertRolePermission(viewer.getId(), newsPage);
        roleMapper.insertRolePermission(viewer.getId(), commentPage);
        roleMapper.insertRolePermission(viewer.getId(), catPage);

        // ── Users ────────────────────────────────────────────────
        User admin = createUser("admin", "admin123", "Admin");
        User editorUser = createUser("editor", "admin123", "Editor");
        User viewerUser = createUser("viewer", "admin123", "Viewer");

        // ── User-Role assignments ────────────────────────────────
        userMapper.insertUserRole(admin.getId(), superAdmin.getId());
        userMapper.insertUserRole(editorUser.getId(), editor.getId());
        userMapper.insertUserRole(viewerUser.getId(), viewer.getId());

        // ── Default categories ───────────────────────────────────
        createCategory("科技", 1);
        createCategory("财经", 2);
        createCategory("体育", 3);
        createCategory("娱乐", 4);
        createCategory("教育", 5);
    }

    private Role createRole(String name, String code, String desc) {
        Role r = new Role();
        r.setRoleName(name);
        r.setRoleCode(code);
        r.setDescription(desc);
        r.setStatus(1);
        roleMapper.insert(r);
        return r;
    }

    private long createPermission(String name, String code, String type) {
        Permission p = new Permission();
        p.setPermName(name);
        p.setPermCode(code);
        p.setPermType(type);
        p.setParentId(0L);
        p.setSortOrder(0);
        permissionMapper.insert(p);
        return p.getId();
    }

    private User createUser(String username, String password, String nickname) {
        User u = new User();
        u.setUsername(username);
        u.setPassword(passwordEncoder.encode(password));
        u.setNickname(nickname);
        u.setStatus(1);
        userMapper.insert(u);
        return u;
    }

    private void createCategory(String name, int sortOrder) {
        Category c = new Category();
        c.setName(name);
        c.setSortOrder(sortOrder);
        c.setStatus(1);
        categoryMapper.insert(c);
    }
}
