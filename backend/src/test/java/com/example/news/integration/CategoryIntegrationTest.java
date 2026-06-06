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

@DisplayName("Category Integration — 分类管理全链路")
class CategoryIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    @Nested
    @DisplayName("分类 CRUD")
    class CategoryCrudTests {

        @Test
        @DisplayName("创建 → 查询 → 更新 → 删除完整流程")
        void shouldCompleteCrudFlow() throws Exception {
            // Create
            String createResp = mockMvc.perform(post("/api/categories")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"集成测试分类\",\"description\":\"desc\",\"sortOrder\":10}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.id").exists())
                    .andReturn().getResponse().getContentAsString();
            long id = objectMapper.readTree(createResp).get("data").get("id").asLong();

            // Read
            mockMvc.perform(get("/api/categories/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.name").value("集成测试分类"));

            // Update
            mockMvc.perform(put("/api/categories/{id}", id)
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"已更新分类\",\"sortOrder\":20}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.name").value("已更新分类"));

            // Delete
            mockMvc.perform(delete("/api/categories/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("缺少分类名称 → 400")
        void shouldRejectMissingName() throws Exception {
            mockMvc.perform(post("/api/categories")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"\"}"))
                    .andExpect(status().isBadRequest());
        }
    }

    @Nested
    @DisplayName("树形结构")
    class TreeStructureTests {

        @Test
        @DisplayName("全部启用分类(树形) → 返回嵌套结构")
        void shouldReturnTreeHierarchy() throws Exception {
            mockMvc.perform(get("/api/categories/all")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data").isArray());
        }

        @Test
        @DisplayName("创建子分类")
        void shouldCreateChildCategory() throws Exception {
            // Create parent
            String parentResp = mockMvc.perform(post("/api/categories")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"父分类\",\"description\":\"parent\"}"))
                    .andReturn().getResponse().getContentAsString();
            long parentId = objectMapper.readTree(parentResp).get("data").get("id").asLong();

            // Create child
            mockMvc.perform(post("/api/categories")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"子分类\",\"parentId\":" + parentId + "}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.parentId").value(parentId));
        }

        @Test
        @DisplayName("有子分类 → 不允删除父分类")
        void shouldNotDeleteParentWithChildren() throws Exception {
            // Create parent + child quickly
            String parentResp = mockMvc.perform(post("/api/categories")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"name\":\"有子的父分类\"}"))
                    .andReturn().getResponse().getContentAsString();
            long parentId = objectMapper.readTree(parentResp).get("data").get("id").asLong();

            mockMvc.perform(post("/api/categories")
                    .header("Authorization", "Bearer " + adminToken)
                    .contentType(MediaType.APPLICATION_JSON)
                    .content("{\"name\":\"子\",\"parentId\":" + parentId + "}"));

            // Try to delete parent
            mockMvc.perform(delete("/api/categories/{id}", parentId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().is4xxClientError());
        }
    }

    @Nested
    @DisplayName("分类列表")
    class CategoryListTests {

        @Test
        @DisplayName("分页查询")
        void shouldPaginate() throws Exception {
            mockMvc.perform(get("/api/categories")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.records").isArray());
        }
    }
}
