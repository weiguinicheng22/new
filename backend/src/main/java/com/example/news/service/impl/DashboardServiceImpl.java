package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.example.news.dto.CommentVO;
import com.example.news.dto.DashboardStatsVO;
import com.example.news.entity.Comment;
import com.example.news.entity.News;
import com.example.news.entity.User;
import com.example.news.mapper.*;
import com.example.news.service.DashboardService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class DashboardServiceImpl implements DashboardService {

    private final NewsMapper newsMapper;
    private final UserMapper userMapper;
    private final CommentMapper commentMapper;
    private final CategoryMapper categoryMapper;

    @Override
    public DashboardStatsVO getDashboardStats() {
        DashboardStatsVO vo = new DashboardStatsVO();

        vo.setTotalNews(newsMapper.selectCount(null));
        long todayNews = newsMapper.selectCount(new LambdaQueryWrapper<News>()
                .ge(News::getCreateTime, LocalDate.now().atStartOfDay()));
        vo.setTodayNews(todayNews);
        long pendingNews = newsMapper.selectCount(new LambdaQueryWrapper<News>()
                .eq(News::getStatus, "pending"));
        vo.setPendingNews(pendingNews);
        vo.setTotalUsers(userMapper.selectCount(null));

        // Trend: last 7 days
        vo.setTrend(newsMapper.getDailyTrend(LocalDate.now().minusDays(6).atStartOfDay()));

        // Category distribution
        vo.setCategoryDistribution(newsMapper.getCategoryDistribution());

        // Recent comments (top 5)
        List<Comment> comments = commentMapper.selectList(
                new LambdaQueryWrapper<Comment>()
                        .orderByDesc(Comment::getCreateTime)
                        .last("LIMIT 5")
        );
        List<CommentVO> recentComments = new ArrayList<>();
        for (Comment c : comments) {
            CommentVO cv = new CommentVO();
            cv.setId(c.getId());
            cv.setNewsId(c.getNewsId());
            cv.setUserId(c.getUserId());
            cv.setContent(c.getContent());
            cv.setStatus(c.getStatus());
            cv.setCreateTime(c.getCreateTime());
            var user = userMapper.selectById(c.getUserId());
            if (user != null) cv.setUsername(user.getNickname() != null ? user.getNickname() : user.getUsername());
            var news = newsMapper.selectById(c.getNewsId());
            if (news != null) cv.setNewsTitle(news.getTitle());
            recentComments.add(cv);
        }
        vo.setRecentComments(recentComments);

        return vo;
    }
}
