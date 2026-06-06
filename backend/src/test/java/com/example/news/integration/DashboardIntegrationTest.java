package com.example.news.integration;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("Dashboard Integration — 仪表盘模块")
class DashboardIntegrationTest extends AbstractIntegrationTest {

    @Nested
    @DisplayName("统计接口")
    class StatsTests {

        @Test
        @DisplayName("获取仪表盘统计数据")
        void shouldReturnDashboardStats() throws Exception {
            mockMvc.perform(get("/api/dashboard/stats")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.code").value(200))
                    .andExpect(jsonPath("$.data").exists());
        }

        @Test
        @DisplayName("无 Token → 401")
        void shouldRejectUnauthorized() throws Exception {
            mockMvc.perform(get("/api/dashboard/stats"))
                    .andExpect(status().isUnauthorized());
        }
    }

    @Nested
    @DisplayName("图表数据")
    class ChartTests {

        @Test
        @DisplayName("获取图表趋势数据")
        void shouldReturnChartData() throws Exception {
            mockMvc.perform(get("/api/dashboard/chart")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data").exists());
        }
    }

    @Nested
    @DisplayName("最新评论")
    class LatestCommentsTests {

        @Test
        @DisplayName("获取最新评论列表")
        void shouldReturnLatestComments() throws Exception {
            mockMvc.perform(get("/api/dashboard/latest-comments")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data").isArray());
        }
    }
}
