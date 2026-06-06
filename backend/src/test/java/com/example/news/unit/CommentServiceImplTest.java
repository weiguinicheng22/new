package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.CommentVO;
import com.example.news.entity.Comment;
import com.example.news.entity.User;
import com.example.news.mapper.CommentMapper;
import com.example.news.mapper.NewsMapper;
import com.example.news.mapper.UserMapper;
import com.example.news.service.impl.CommentServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("CommentService 单元测试")
class CommentServiceImplTest {

    @Mock CommentMapper commentMapper;
    @Mock UserMapper userMapper;
    @Mock NewsMapper newsMapper;
    @InjectMocks CommentServiceImpl commentService;

    @Nested
    @DisplayName("createComment")
    class CreateCommentTests {

        @Test
        @DisplayName("正常创建评论")
        void shouldCreateComment() {
            when(commentMapper.insert(any(Comment.class))).thenReturn(1);
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            CommentVO result = commentService.createComment(1L, 1L, "Good article!", null);

            assertThat(result.getContent()).isEqualTo("Good article!");
            assertThat(result.getStatus()).isEqualTo(1);
        }

        @Test
        @DisplayName("空内容抛出异常")
        void shouldThrowWhenContentEmpty() {
            assertThatThrownBy(() -> commentService.createComment(1L, 1L, "", null))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("评论内容不能为空");

            assertThatThrownBy(() -> commentService.createComment(1L, 1L, "  ", null))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("评论内容不能为空");
        }

        @Test
        @DisplayName("敏感词过滤")
        void shouldFilterSensitiveWords() {
            when(commentMapper.insert(any(Comment.class))).thenAnswer(inv -> {
                Comment c = inv.getArgument(0);
                assertThat(c.getContent()).doesNotContain("暴力");
                assertThat(c.getContent()).contains("***");
                assertThat(c.getStatus()).isEqualTo(0);
                return 1;
            });
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            commentService.createComment(1L, 1L, "This is 暴力 content", null);

            verify(commentMapper).insert(any(Comment.class));
        }

        @Test
        @DisplayName("敏感词不区分大小写")
        void shouldFilterCaseInsensitive() {
            when(commentMapper.insert(any(Comment.class))).thenAnswer(inv -> {
                Comment c = inv.getArgument(0);
                assertThat(c.getContent()).contains("***");
                return 1;
            });
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            commentService.createComment(1L, 1L, "FUCK this", null);

            verify(commentMapper).insert(any(Comment.class));
        }

        @Test
        @DisplayName("多条敏感词同时过滤")
        void shouldFilterMultipleSensitiveWords() {
            when(commentMapper.insert(any(Comment.class))).thenAnswer(inv -> {
                Comment c = inv.getArgument(0);
                assertThat(c.getContent()).doesNotContain("色情", "赌博");
                return 1;
            });
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            commentService.createComment(1L, 1L, "涉及色情和赌博", null);
        }

        @Test
        @DisplayName("回复评论")
        void shouldCreateReplyComment() {
            when(commentMapper.insert(any(Comment.class))).thenAnswer(inv -> {
                Comment c = inv.getArgument(0);
                assertThat(c.getParentId()).isEqualTo(5L);
                return 1;
            });
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            commentService.createComment(1L, 1L, "Nice reply", 5L);
        }
    }

    @Nested
    @DisplayName("listComments")
    class ListCommentsTests {

        @Test
        @DisplayName("正常分页查询")
        void shouldReturnPagedComments() {
            var comment = TestDataBuilder.createComment(1L, 1L, 1L, "Test", 1);
            var page = new Page<Comment>(1, 10, 1);
            page.setRecords(List.of(comment));

            when(commentMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);
            when(userMapper.selectById(1L)).thenReturn(TestDataBuilder.createUser(1L, "user", "pw", "User", 1));
            when(newsMapper.selectById(1L)).thenReturn(TestDataBuilder.createNews(1L, "News", "published", 1L, 1L));

            Page<CommentVO> result = commentService.listComments(1, 10, null, null);

            assertThat(result.getRecords()).hasSize(1);
        }

        @Test
        @DisplayName("按新闻ID筛选")
        void shouldFilterByNewsId() {
            when(commentMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                    .thenReturn(new Page<>(1, 10, 0));

            Page<CommentVO> result = commentService.listComments(1, 10, 1L, null);

            assertThat(result.getRecords()).isEmpty();
        }
    }

    @Nested
    @DisplayName("approveComment")
    class ApproveCommentTests {

        @Test
        @DisplayName("正常审核通过")
        void shouldApproveComment() {
            var comment = TestDataBuilder.createComment(1L, 1L, 1L, "Test", 0);
            when(commentMapper.selectById(1L)).thenReturn(comment);

            assertThatCode(() -> commentService.approveComment(1L)).doesNotThrowAnyException();
            assertThat(comment.getStatus()).isEqualTo(1);
        }

        @Test
        @DisplayName("评论不存在抛出异常")
        void shouldThrowWhenNotFound() {
            when(commentMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> commentService.approveComment(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("评论不存在");
        }
    }

    @Nested
    @DisplayName("deleteComment")
    class DeleteCommentTests {

        @Test
        @DisplayName("正常删除评论")
        void shouldDeleteComment() {
            var comment = TestDataBuilder.createComment(1L, 1L, 1L, "Test", 1);
            when(commentMapper.selectById(1L)).thenReturn(comment);

            assertThatCode(() -> commentService.deleteComment(1L)).doesNotThrowAnyException();
            verify(commentMapper).deleteById(1L);
        }
    }
}
