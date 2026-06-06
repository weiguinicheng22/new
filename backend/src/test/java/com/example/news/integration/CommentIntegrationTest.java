package com.example.news.integration;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("Comment Integration — 评论管理全链路")
class CommentIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    private Long newsId;

    @BeforeEach
    void createTestNews() throws Exception {
        String resp = mockMvc.perform(post("/api/news")
                        .header("Authorization", "Bearer " + adminToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                            {"title":"评论测试新闻","content":"<p>Test</p>","summary":"Test","categoryId":1,"status":"published"}
                            """))
                .andReturn().getResponse().getContentAsString();
        newsId = objectMapper.readTree(resp).get("data").get("id").asLong();
    }

    @Nested
    @DisplayName("评论 CRUD")
    class CommentCrudTests {

        @Test
        @DisplayName("创建评论 → 查询新闻评论列表 → 删除")
        void shouldCompleteCrudFlow() throws Exception {
            // Create comment
            String commentResp = mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"集成测试评论\"}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.id").exists())
                    .andReturn().getResponse().getContentAsString();
            long commentId = objectMapper.readTree(commentResp).get("data").get("id").asLong();

            // List comments by news
            mockMvc.perform(get("/api/comments?newsId=" + newsId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.records").isArray());

            // Delete
            mockMvc.perform(delete("/api/comments/{id}", commentId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("空内容 → 400")
        void shouldRejectEmptyContent() throws Exception {
            mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"\"}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        @DisplayName("回复评论(嵌套)")
        void shouldCreateReply() throws Exception {
            // Create parent comment
            String parentResp = mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"父评论\"}"))
                    .andReturn().getResponse().getContentAsString();
            long parentId = objectMapper.readTree(parentResp).get("data").get("id").asLong();

            // Reply
            mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"回复评论\",\"parentId\":" + parentId + "}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.parentId").value(parentId));
        }
    }

    @Nested
    @DisplayName("评论审核")
    class CommentApprovalTests {

        @Test
        @DisplayName("审核通过评论")
        void shouldApproveComment() throws Exception {
            String resp = mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"待审评论\"}"))
                    .andReturn().getResponse().getContentAsString();
            long commentId = objectMapper.readTree(resp).get("data").get("id").asLong();

            mockMvc.perform(put("/api/comments/{id}/approve", commentId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }

        @Test
        @DisplayName("拒绝评论")
        void shouldRejectComment() throws Exception {
            String resp = mockMvc.perform(post("/api/comments")
                            .header("Authorization", "Bearer " + adminToken)
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"newsId\":" + newsId + ",\"content\":\"待审评论2\"}"))
                    .andReturn().getResponse().getContentAsString();
            long commentId = objectMapper.readTree(resp).get("data").get("id").asLong();

            mockMvc.perform(put("/api/comments/{id}/reject", commentId)
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk());
        }
    }
}
