package com.example.news.contract;

import com.example.news.entity.Category;
import com.example.news.entity.Permission;
import com.example.news.entity.Role;
import com.example.news.entity.User;
import com.example.news.mapper.CategoryMapper;
import com.example.news.mapper.PermissionMapper;
import com.example.news.mapper.RoleMapper;
import com.example.news.mapper.UserMapper;
import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.response.Response;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.TestInstance;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
public abstract class ContractTestBase {

    @LocalServerPort
    protected int port;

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
    private static boolean dataInitialized = false;

    @BeforeAll
    void initBase() {
        RestAssured.baseURI = "http://localhost";
        RestAssured.port = port;
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
    }

    @BeforeEach
    void setUpAuth() {
        if (!dataInitialized) {
            initSeedData();
            dataInitialized = true;
        }

        if (adminToken == null) {
            adminToken = RestAssured.given()
                    .contentType(ContentType.JSON)
                    .body("{\"username\":\"admin\",\"password\":\"admin123\"}")
                    .post("/api/auth/login")
                    .then().statusCode(200)
                    .extract().path("data.token");
        }
    }

    private void initSeedData() {
        Role superAdmin = new Role();
        superAdmin.setRoleName("超级管理员");
        superAdmin.setRoleCode("super_admin");
        superAdmin.setDescription("拥有所有权限");
        superAdmin.setStatus(1);
        roleMapper.insert(superAdmin);

        String[][] permDefs = {
            {"系统管理", "system", "menu"}, {"用户管理", "user:page", "menu"},
            {"角色管理", "role:page", "menu"}, {"新闻管理", "news:page", "menu"},
            {"分类管理", "category:page", "menu"}, {"评论管理", "comment:page", "menu"},
            {"创建用户", "user:create", "button"}, {"编辑用户", "user:update", "button"},
            {"删除用户", "user:delete", "button"}, {"创建角色", "role:create", "button"},
            {"编辑角色", "role:update", "button"}, {"删除角色", "role:delete", "button"},
            {"创建新闻", "news:create", "button"}, {"编辑新闻", "news:update", "button"},
            {"删除新闻", "news:delete", "button"}, {"审核新闻", "news:approve", "button"},
            {"发布新闻", "news:publish", "button"}, {"创建分类", "category:create", "button"},
            {"编辑分类", "category:update", "button"}, {"删除分类", "category:delete", "button"},
        };
        for (String[] p : permDefs) {
            Permission perm = new Permission();
            perm.setPermName(p[0]);
            perm.setPermCode(p[1]);
            perm.setPermType(p[2]);
            permissionMapper.insert(perm);
            roleMapper.insertRolePermission(superAdmin.getId(), perm.getId());
        }

        User admin = new User();
        admin.setUsername("admin");
        admin.setPassword(passwordEncoder.encode("admin123"));
        admin.setNickname("Admin");
        admin.setStatus(1);
        userMapper.insert(admin);
        userMapper.insertUserRole(admin.getId(), superAdmin.getId());

        Category cat = new Category();
        cat.setName("科技");
        cat.setSortOrder(1);
        cat.setStatus(1);
        categoryMapper.insert(cat);
    }
}
