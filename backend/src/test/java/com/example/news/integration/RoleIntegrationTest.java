package com.example.news.integration;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("Role Integration — 角色管理全链路")
class RoleIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    @Nested
    @DisplayName("角色 CRUD")
    class RoleCrudTests {

        @Test
        @DisplayName("创建 → 查询 → 更新 → 删除完整流程")
        void shouldCompleteCrudFlow() throws Exception {
            // Create
            String createResp = mockMvc.perform(post("/api/roles")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("""
                                {"roleName":"测试角色","roleCode":"test_role","description":"测试用角色"}
                                """))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.id").exists())
                    .andReturn().getResponse().getContentAsString();
            long id = objectMapper.readTree(createResp).get("data").get("id").asLong();

            // Read
            mockMvc.perform(get("/api/roles/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.roleName").value("测试角色"));

            // Update
            mockMvc.perform(put("/api/roles/{id}", id)
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("""
                                {"roleName":"已更新角色","description":"updated"}
                                """))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.roleName").value("已更新角色"));

            // Delete
            mockMvc.perform(delete("/api/roles/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("缺少必填字段 → 400")
        void shouldRejectMissingFields() throws Exception {
            mockMvc.perform(post("/api/roles")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        @DisplayName("重复角色编码 → 400")
        void shouldRejectDuplicateCode() throws Exception {
            String json = """
                {"roleName":"重复角色","roleCode":"super_admin","description":"dup"}
                """;
            mockMvc.perform(post("/api/roles")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(json))
                    .andExpect(status().is4xxClientError());
        }
    }

    @Nested
    @DisplayName("角色列表")
    class RoleListTests {

        @Test
        @DisplayName("分页查询")
        void shouldListRoles() throws Exception {
            mockMvc.perform(get("/api/roles")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.records").isArray());
        }

        @Test
        @DisplayName("全部角色(不分页)")
        void shouldListAllRoles() throws Exception {
            mockMvc.perform(get("/api/roles/all")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data").isArray());
        }
    }

    @Nested
    @DisplayName("角色权限配置")
    class RolePermissionTests {

        @Test
        @DisplayName("获取角色权限列表")
        void shouldGetRolePermissions() throws Exception {
            mockMvc.perform(get("/api/roles/1/permissions")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("更新角色权限")
        void shouldUpdateRolePermissions() throws Exception {
            mockMvc.perform(put("/api/roles/3/permissions")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("[1,2,3]"))
                    .andExpect(status().isOk());
        }
    }
}
