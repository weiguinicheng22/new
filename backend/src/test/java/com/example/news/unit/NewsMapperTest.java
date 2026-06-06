package com.example.news.unit;

import com.example.news.entity.Category;
import com.example.news.entity.News;
import com.example.news.mapper.CategoryMapper;
import com.example.news.mapper.NewsMapper;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.*;

@SpringBootTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@ActiveProfiles("test")
@Transactional
@DisplayName("NewsMapper H2 集成测试")
class NewsMapperTest {

    @Autowired NewsMapper newsMapper;
    @Autowired CategoryMapper categoryMapper;

    @Test
    @DisplayName("插入新闻并查询")
    void shouldInsertAndSelect() {
        News n = new News();
        n.setTitle("Test News");
        n.setContent("Content");
        n.setAuthorId(1L);
        n.setCategoryId(1L);
        n.setStatus("draft");
        n.setViewCount(0L);
        newsMapper.insert(n);

        News found = newsMapper.selectById(n.getId());
        assertThat(found).isNotNull();
        assertThat(found.getTitle()).isEqualTo("Test News");
    }

    @Test
    @DisplayName("按状态筛选")
    void shouldFilterByStatus() {
        News draft = new News();
        draft.setTitle("Draft");
        draft.setContent("c");
        draft.setStatus("draft");
        draft.setAuthorId(1L);
        newsMapper.insert(draft);

        News published = new News();
        published.setTitle("Published");
        published.setContent("c");
        published.setStatus("published");
        published.setAuthorId(1L);
        newsMapper.insert(published);

        var wrapper = new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<News>()
                .eq(News::getStatus, "draft");
        List<News> drafts = newsMapper.selectList(wrapper);
        assertThat(drafts).hasSize(1);
        assertThat(drafts.get(0).getTitle()).isEqualTo("Draft");
    }

    @Test
    @DisplayName("浏览量自增")
    void shouldIncrementViewCount() {
        News n = new News();
        n.setTitle("News");
        n.setContent("c");
        n.setAuthorId(1L);
        n.setViewCount(10L);
        newsMapper.insert(n);

        newsMapper.update(null, new com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper<News>()
                .eq(News::getId, n.getId())
                .setSql("view_count = view_count + 1"));

        News found = newsMapper.selectById(n.getId());
        assertThat(found.getViewCount()).isEqualTo(11L);
    }

    @Test
    @DisplayName("getCategoryDistribution 分类分布统计")
    void shouldGetCategoryDistribution() {
        Category cat = new Category();
        cat.setName("Tech");
        cat.setStatus(1);
        categoryMapper.insert(cat);

        News n = new News();
        n.setTitle("News");
        n.setContent("c");
        n.setCategoryId(cat.getId());
        n.setAuthorId(1L);
        n.setStatus("published");
        newsMapper.insert(n);

        List<Map<String, Object>> distribution = newsMapper.getCategoryDistribution();
        assertThat(distribution).isNotEmpty();
    }

    @Test
    @DisplayName("getDailyTrend 每日趋势")
    void shouldGetDailyTrend() {
        News n = new News();
        n.setTitle("Today");
        n.setContent("c");
        n.setAuthorId(1L);
        n.setStatus("published");
        n.setCreateTime(LocalDateTime.now());
        newsMapper.insert(n);

        List<Map<String, Object>> trend = newsMapper.getDailyTrend(LocalDateTime.now().minusDays(7));
        assertThat(trend).isNotEmpty();
    }
}
