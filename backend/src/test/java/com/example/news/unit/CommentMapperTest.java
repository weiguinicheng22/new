package com.example.news.unit;

import com.example.news.entity.Comment;
import com.example.news.mapper.CommentMapper;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

import static org.assertj.core.api.Assertions.*;

@SpringBootTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@ActiveProfiles("test")
@Transactional
@DisplayName("CommentMapper H2 集成测试")
class CommentMapperTest {

    @Autowired CommentMapper commentMapper;

    @Test
    @DisplayName("插入评论并查询")
    void shouldInsertAndSelect() {
        Comment c = new Comment();
        c.setNewsId(1L);
        c.setUserId(1L);
        c.setContent("Test comment");
        c.setStatus(1);
        commentMapper.insert(c);

        Comment found = commentMapper.selectById(c.getId());
        assertThat(found).isNotNull();
        assertThat(found.getContent()).isEqualTo("Test comment");
    }

    @Test
    @DisplayName("按新闻ID查询评论")
    void shouldFilterByNewsId() {
        Comment c = new Comment();
        c.setNewsId(100L);
        c.setUserId(1L);
        c.setContent("News 100 comment");
        c.setStatus(1);
        commentMapper.insert(c);

        var wrapper = new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<Comment>()
                .eq(Comment::getNewsId, 100L);
        List<Comment> comments = commentMapper.selectList(wrapper);
        assertThat(comments).hasSize(1);
        assertThat(comments.get(0).getNewsId()).isEqualTo(100L);
    }

    @Test
    @DisplayName("按状态筛选评论")
    void shouldFilterByStatus() {
        Comment approved = new Comment();
        approved.setNewsId(1L);
        approved.setUserId(1L);
        approved.setContent("Approved");
        approved.setStatus(1);
        commentMapper.insert(approved);

        Comment pending = new Comment();
        pending.setNewsId(1L);
        pending.setUserId(1L);
        pending.setContent("Pending");
        pending.setStatus(0);
        commentMapper.insert(pending);

        var wrapper = new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<Comment>()
                .eq(Comment::getStatus, 0);
        List<Comment> pendingComments = commentMapper.selectList(wrapper);
        assertThat(pendingComments).hasSize(1);
        assertThat(pendingComments.get(0).getContent()).isEqualTo("Pending");
    }

    @Test
    @DisplayName("逻辑删除评论")
    void shouldLogicDelete() {
        Comment c = new Comment();
        c.setNewsId(1L);
        c.setUserId(1L);
        c.setContent("To delete");
        c.setStatus(1);
        commentMapper.insert(c);
        commentMapper.deleteById(c.getId());

        Comment found = commentMapper.selectById(c.getId());
        assertThat(found).isNull();
    }
}
