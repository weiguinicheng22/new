package com.example.news.dto;

import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
public class DashboardStatsVO {

    private long totalNews;
    private long todayNews;
    private long pendingNews;
    private long totalUsers;
    private List<Map<String, Object>> trend;
    private List<Map<String, Object>> categoryDistribution;
    private List<CommentVO> recentComments;
}
