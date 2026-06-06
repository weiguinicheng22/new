package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.example.news.dto.DashboardStatsVO;
import com.example.news.entity.Comment;
import com.example.news.entity.News;
import com.example.news.mapper.*;
import com.example.news.service.impl.DashboardServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("DashboardService 单元测试")
class DashboardServiceImplTest {

    @Mock NewsMapper newsMapper;
    @Mock UserMapper userMapper;
    @Mock CommentMapper commentMapper;
    @Mock CategoryMapper categoryMapper;
    @InjectMocks DashboardServiceImpl dashboardService;

    @Test
    @DisplayName("获取仪表盘统计数据")
    void shouldReturnDashboardStats() {
        when(newsMapper.selectCount(isNull())).thenReturn(50L);
        when(newsMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(5L, 3L);
        when(userMapper.selectCount(isNull())).thenReturn(10L);
        when(newsMapper.getDailyTrend(any())).thenReturn(List.of(
                Map.of("d", "2026-05-07", "cnt", 8L),
                Map.of("d", "2026-05-08", "cnt", 12L)
        ));
        when(newsMapper.getCategoryDistribution()).thenReturn(List.of(
                Map.of("name", "Tech", "cnt", 20L),
                Map.of("name", "Sports", "cnt", 15L)
        ));

        var comment = TestDataBuilder.createComment(1L, 1L, 1L, "Nice!", 1);
        when(commentMapper.selectList(any(LambdaQueryWrapper.class))).thenReturn(List.of(comment));
        when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
        when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

        DashboardStatsVO result = dashboardService.getDashboardStats();

        assertThat(result.getTotalNews()).isEqualTo(50L);
        assertThat(result.getTodayNews()).isEqualTo(5L);
        assertThat(result.getPendingNews()).isEqualTo(3L);
        assertThat(result.getTotalUsers()).isEqualTo(10L);
        assertThat(result.getTrend()).hasSize(2);
        assertThat(result.getCategoryDistribution()).hasSize(2);
        assertThat(result.getRecentComments()).hasSize(1);
    }
}
