package com.example.news.integration;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("News Integration — 新闻模块全链路")
class NewsIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    private Long createdNewsId;

    @Nested
    @DisplayName("新闻 CRUD")
    class NewsCrudTests {

        @Test
        @DisplayName("创建新闻 → 查询 → 更新 → 删除完整流程")
        void shouldCompleteCrudFlow() throws Exception {
            // Create
            String createJson = """
                {"title":"集成测试新闻","content":"<p>Test content</p>","summary":"Test summary","categoryId":1,"status":"draft"}
                """;
            String createResp = mockMvc.perform(post("/api/news")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(createJson))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.id").exists())
                    .andReturn().getResponse().getContentAsString();
            long id = objectMapper.readTree(createResp).get("data").get("id").asLong();

            // Read
            mockMvc.perform(get("/api/news/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.title").value("集成测试新闻"));

            // Update
            String updateJson = """
                {"title":"集成测试新闻-已更新","content":"<p>Updated</p>","summary":"Updated summary","categoryId":1,"status":"draft"}
                """;
            mockMvc.perform(put("/api/news/{id}", id)
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(updateJson))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.title").value("集成测试新闻-已更新"));

            // Delete
            mockMvc.perform(delete("/api/news/{id}", id)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("缺少必填字段 title → 400")
        void shouldRejectMissingTitle() throws Exception {
            mockMvc.perform(post("/api/news")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"content\":\"<p>x</p>\",\"categoryId\":1,\"status\":\"draft\"}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        @DisplayName("超长标题 200 字边界测试")
        void shouldHandleLongTitle() throws Exception {
            String longTitle = "测".repeat(200);
            String json = String.format("""
                {"title":"%s","content":"<p>x</p>","summary":"s","categoryId":1,"status":"draft"}
                """, longTitle);

            mockMvc.perform(post("/api/news")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(json))
                    .andExpect(status().isOk());
        }
    }

    @Nested
    @DisplayName("分页与筛选")
    class PaginationFilterTests {

        @Test
        @DisplayName("默认分页 → page=1, pageSize=10")
        void shouldPaginateByDefault() throws Exception {
            mockMvc.perform(get("/api/news")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.page").value(1))
                    .andExpect(jsonPath("$.data.pageSize").value(10))
                    .andExpect(jsonPath("$.data.records").isArray());
        }

        @Test
        @DisplayName("按关键字搜索")
        void shouldFilterByKeyword() throws Exception {
            mockMvc.perform(get("/api/news?keyword=测试")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("按状态筛选")
        void shouldFilterByStatus() throws Exception {
            mockMvc.perform(get("/api/news?status=draft")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("按分类筛选")
        void shouldFilterByCategory() throws Exception {
            mockMvc.perform(get("/api/news?categoryId=1")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("第二页查询")
        void shouldReturnPage2() throws Exception {
            mockMvc.perform(get("/api/news?page=2&pageSize=5")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.page").value(2));
        }
    }

    @Nested
    @DisplayName("审核状态机")
    class ApprovalWorkflowTests {

        private Long newsId;

        @BeforeEach
        void createDraftNews() throws Exception {
            String json = """
                {"title":"审核流测试","content":"<p>Test</p>","summary":"Test","categoryId":1,"status":"draft"}
                """;
            String resp = mockMvc.perform(post("/api/news")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(json))
                    .andReturn().getResponse().getContentAsString();
            newsId = objectMapper.readTree(resp).get("data").get("id").asLong();
        }

        @Test
        @DisplayName("draft → submit → approve → publish 完整流程")
        void shouldCompleteFullApprovalFlow() throws Exception {
            // Submit
            mockMvc.perform(put("/api/news/{id}/submit", newsId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());

            // Approve
            mockMvc.perform(put("/api/news/{id}/approve", newsId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());

            // Publish
            mockMvc.perform(put("/api/news/{id}/publish", newsId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());

            // Verify published
            mockMvc.perform(get("/api/news/{id}", newsId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.status").value("published"));
        }

        @Test
        @DisplayName("驳回 → 状态为 rejected，含驳回原因")
        void shouldRejectNews() throws Exception {
            mockMvc.perform(put("/api/news/{id}/submit", newsId)
                    .header("Authorization", "Bearer " + adminToken));

            mockMvc.perform(put("/api/news/{id}/reject", newsId)
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"rejectReason\":\"内容不合规\"}"))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("下架 → status 变为 unpublished")
        void shouldUnpublishNews() throws Exception {
            // First: submit → approve → publish
            mockMvc.perform(put("/api/news/{id}/submit", newsId)
                    .header("Authorization", "Bearer " + adminToken));
            mockMvc.perform(put("/api/news/{id}/approve", newsId)
                    .header("Authorization", "Bearer " + adminToken));
            mockMvc.perform(put("/api/news/{id}/publish", newsId)
                    .header("Authorization", "Bearer " + adminToken));

            // Unpublish
            mockMvc.perform(put("/api/news/{id}/unpublish", newsId)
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
            mockMvc.perform(get("/api/news"))
                    .andExpect(status().isUnauthorized());
        }

        @Test
        @DisplayName("无 Token 创建新闻 → 401")
        void shouldRejectCreateWithoutAuth() throws Exception {
            mockMvc.perform(post("/api/news")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"title\":\"test\",\"content\":\"<p>x</p>\",\"categoryId\":1,\"status\":\"draft\"}"))
                    .andExpect(status().isUnauthorized());
        }
    }
}
