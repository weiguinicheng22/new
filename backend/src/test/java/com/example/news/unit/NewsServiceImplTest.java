package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.*;
import com.example.news.entity.*;
import com.example.news.mapper.*;
import com.example.news.security.JwtTokenProvider;
import com.example.news.service.impl.NewsServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("NewsService 单元测试")
class NewsServiceImplTest {

    @Mock NewsMapper newsMapper;
    @Mock UserMapper userMapper;
    @Mock CategoryMapper categoryMapper;
    @InjectMocks NewsServiceImpl newsService;

    @Nested
    @DisplayName("listNews - 新闻列表查询")
    class ListNewsTests {

        @Test
        @DisplayName("正常分页查询")
        void shouldReturnPagedResults() {
            var news = TestDataBuilder.createNews(1L, "Test", "draft", 1L, 1L);
            news.setCategoryName("Tech");
            var page = new Page<News>(1, 10, 1);
            page.setRecords(List.of(news));

            when(newsMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1));

            Page<NewsVO> result = newsService.listNews(1, 10, null, null, null);

            assertThat(result.getRecords()).hasSize(1);
            assertThat(result.getRecords().get(0).getTitle()).isEqualTo("Test");
            assertThat(result.getTotal()).isEqualTo(1);
        }

        @Test
        @DisplayName("按分类筛选")
        void shouldFilterByCategory() {
            when(newsMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                    .thenReturn(new Page<>(1, 10, 0));

            Page<NewsVO> result = newsService.listNews(1, 10, null, null, 2L);

            assertThat(result.getRecords()).isEmpty();
        }

        @Test
        @DisplayName("按状态筛选")
        void shouldFilterByStatus() {
            when(newsMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                    .thenReturn(new Page<>(1, 10, 0));

            Page<NewsVO> result = newsService.listNews(1, 10, null, "published", null);

            assertThat(result.getRecords()).isEmpty();
        }

        @Test
        @DisplayName("按关键字搜索")
        void shouldSearchByKeyword() {
            var news = TestDataBuilder.createNews(1L, "Breaking News", "draft", 1L, 1L);
            var page = new Page<News>(1, 10, 1);
            page.setRecords(List.of(news));

            when(newsMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1));

            Page<NewsVO> result = newsService.listNews(1, 10, "Breaking", null, null);

            assertThat(result.getRecords()).hasSize(1);
            assertThat(result.getRecords().get(0).getTitle()).isEqualTo("Breaking News");
        }

        @Test
        @DisplayName("空关键字过滤")
        void shouldHandleBlankKeyword() {
            var news = TestDataBuilder.createNews(1L, "News", "draft", 1L, 1L);
            var page = new Page<News>(1, 10, 1);
            page.setRecords(List.of(news));

            when(newsMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1));

            Page<NewsVO> result = newsService.listNews(1, 10, "  ", null, null);

            assertThat(result.getRecords()).hasSize(1);
        }
    }

    @Nested
    @DisplayName("getNewsById - 新闻详情")
    class GetNewsByIdTests {

        @Test
        @DisplayName("正常查询并增加浏览量")
        void shouldReturnNewsAndIncrementViews() {
            var news = TestDataBuilder.createNews(1L, "Test", "published", 1L, 1L);
            news.setViewCount(5L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.update(any(), any())).thenReturn(1);
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1));

            NewsVO result = newsService.getNewsById(1L);

            assertThat(result.getTitle()).isEqualTo("Test");
            verify(newsMapper).update(isNull(), any());
        }

        @Test
        @DisplayName("新闻不存在抛出异常")
        void shouldThrowWhenNewsNotFound() {
            when(newsMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> newsService.getNewsById(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("新闻不存在");
        }
    }

    @Nested
    @DisplayName("createNews - 创建新闻")
    class CreateNewsTests {

        @Test
        @DisplayName("正常创建新闻")
        void shouldCreateNews() {
            NewsCreateRequest req = TestDataBuilder.createNewsRequest("New", "draft", 1L);
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "author", "pw", "Author", 1));
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(newsMapper.insert(any(News.class))).thenReturn(1);

            NewsVO result = newsService.createNews(req, 1L);

            assertThat(result.getTitle()).isEqualTo("New");
            assertThat(result.getStatus()).isEqualTo("draft");
        }

        @Test
        @DisplayName("创建时默认为draft状态")
        void shouldDefaultToDraftStatus() {
            NewsCreateRequest req = TestDataBuilder.createNewsRequest("New", null, 1L);
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "author", "pw", "Author", 1));
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(newsMapper.insert(any(News.class))).thenReturn(1);

            NewsVO result = newsService.createNews(req, 1L);

            assertThat(result.getStatus()).isEqualTo("draft");
        }
    }

    @Nested
    @DisplayName("updateNews - 更新新闻")
    class UpdateNewsTests {

        @Test
        @DisplayName("正常更新新闻")
        void shouldUpdateNews() {
            var news = TestDataBuilder.createNews(1L, "Old", "draft", 1L, 1L);
            NewsUpdateRequest req = new NewsUpdateRequest();
            req.setTitle("Updated");
            req.setContent("New content");

            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);
            when(categoryMapper.selectById(1L)).thenReturn(TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1));
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1));

            NewsVO result = newsService.updateNews(1L, req);

            assertThat(result.getTitle()).isEqualTo("Updated");
        }

        @Test
        @DisplayName("更新不存在的新闻抛出异常")
        void shouldThrowWhenNewsNotFound() {
            when(newsMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> newsService.updateNews(999L, new NewsUpdateRequest()))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("新闻不存在");
        }
    }

    @Nested
    @DisplayName("deleteNews - 删除新闻")
    class DeleteNewsTests {

        @Test
        @DisplayName("正常删除新闻")
        void shouldDeleteNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "draft", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.deleteById(1L)).thenReturn(1);

            assertThatCode(() -> newsService.deleteNews(1L)).doesNotThrowAnyException();
            verify(newsMapper).deleteById(1L);
        }

        @Test
        @DisplayName("删除不存在的新闻抛出异常")
        void shouldThrowWhenNewsNotFound() {
            when(newsMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> newsService.deleteNews(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("新闻不存在");
        }
    }

    @Nested
    @DisplayName("审核流状态机")
    class WorkflowTests {

        @Test
        @DisplayName("draft -> submit -> pending")
        void shouldSubmitDraftNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "draft", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.submitNews(1L);

            assertThat(news.getStatus()).isEqualTo("pending");
        }

        @Test
        @DisplayName("rejected -> submit -> pending")
        void shouldSubmitRejectedNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "rejected", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.submitNews(1L);

            assertThat(news.getStatus()).isEqualTo("pending");
        }

        @Test
        @DisplayName("published 不能直接提交")
        void shouldNotSubmitPublishedNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "published", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);

            assertThatThrownBy(() -> newsService.submitNews(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("提交审核");
        }

        @Test
        @DisplayName("pending -> approve -> approved")
        void shouldApprovePendingNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "pending", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.approveNews(1L);

            assertThat(news.getStatus()).isEqualTo("approved");
        }

        @Test
        @DisplayName("draft 直接审核应失败")
        void shouldNotApproveDraftNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "draft", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);

            assertThatThrownBy(() -> newsService.approveNews(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("待审核");
        }

        @Test
        @DisplayName("pending -> reject -> rejected")
        void shouldRejectPendingNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "pending", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.rejectNews(1L, "内容不合适");

            assertThat(news.getStatus()).isEqualTo("rejected");
            assertThat(news.getRejectReason()).isEqualTo("内容不合适");
        }

        @Test
        @DisplayName("approved -> publish -> published")
        void shouldPublishApprovedNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "approved", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.publishNews(1L);

            assertThat(news.getStatus()).isEqualTo("published");
            assertThat(news.getPublishTime()).isNotNull();
        }

        @Test
        @DisplayName("pending 不能直接发布")
        void shouldNotPublishPendingNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "pending", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);

            assertThatThrownBy(() -> newsService.publishNews(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("已通过");
        }

        @Test
        @DisplayName("published -> unpublish -> draft")
        void shouldUnpublishNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "published", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);
            when(newsMapper.updateById(any(News.class))).thenReturn(1);

            newsService.unpublishNews(1L);

            assertThat(news.getStatus()).isEqualTo("draft");
            assertThat(news.getPublishTime()).isNull();
        }

        @Test
        @DisplayName("draft 不能下架")
        void shouldNotUnpublishDraftNews() {
            var news = TestDataBuilder.createNews(1L, "Test", "draft", 1L, 1L);
            when(newsMapper.selectById(1L)).thenReturn(news);

            assertThatThrownBy(() -> newsService.unpublishNews(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("已发布");
        }
    }
}
