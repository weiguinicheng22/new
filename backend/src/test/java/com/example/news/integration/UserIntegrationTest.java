package com.example.news.integration;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("User Integration — 用户管理全链路")
class UserIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    @Nested
    @DisplayName("用户 CRUD")
    class UserCrudTests {

        @Test
        @DisplayName("创建 → 查询 → 更新 → 删除完整流程")
        void shouldCompleteCrudFlow() throws Exception {
            // Create
            String createResp = mockMvc.perform(post("/api/users")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("""
                                {"username":"testuser","password":"Test123456","nickname":"测试用户","email":"test@test.com"}
                                """))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.id").exists())
                    .andReturn().getResponse().getContentAsString();
            long id = objectMapper.readTree(createResp).get("data").get("id").asLong();

            // Read
            mockMvc.perform(get("/api/users/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.username").value("testuser"));

            // Update
            mockMvc.perform(put("/api/users/{id}", id)
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("""
                                {"nickname":"已更新用户","email":"updated@test.com"}
                                """))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.nickname").value("已更新用户"));

            // Delete
            mockMvc.perform(delete("/api/users/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("缺少必填字段 → 400")
        void shouldRejectMissingFields() throws Exception {
            mockMvc.perform(post("/api/users")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"username\":\"\"}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        @DisplayName("重复用户名 → 400")
        void shouldRejectDuplicateUsername() throws Exception {
            String json = """
                {"username":"admin","password":"Test123456","nickname":"dup","email":"dup@test.com"}
                """;
            mockMvc.perform(post("/api/users")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(json))
                    .andExpect(status().isBadRequest());
        }
    }

    @Nested
    @DisplayName("用户列表")
    class UserListTests {

        @Test
        @DisplayName("分页查询")
        void shouldListUsers() throws Exception {
            mockMvc.perform(get("/api/users")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.records").isArray())
                    .andExpect(jsonPath("$.data.total").isNumber());
        }

        @Test
        @DisplayName("按关键字搜索")
        void shouldSearchByKeyword() throws Exception {
            mockMvc.perform(get("/api/users?keyword=admin")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("按状态筛选")
        void shouldFilterByStatus() throws Exception {
            mockMvc.perform(get("/api/users?status=1")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }
    }

    @Nested
    @DisplayName("权限控制")
    class PermissionControlTests {

        @Test
        @DisplayName("无 Token → 401")
        void shouldRejectUnauthorized() throws Exception {
            mockMvc.perform(get("/api/users"))
                    .andExpect(status().isUnauthorized());
        }
    }
}
