package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.CommentVO;
import com.example.news.entity.Comment;
import com.example.news.entity.News;
import com.example.news.entity.User;
import com.example.news.mapper.CommentMapper;
import com.example.news.mapper.NewsMapper;
import com.example.news.mapper.UserMapper;
import com.example.news.service.CommentService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
public class CommentServiceImpl implements CommentService {

    private final CommentMapper commentMapper;
    private final UserMapper userMapper;
    private final NewsMapper newsMapper;

    private static final Set<String> SENSITIVE_WORDS = Set.of(
            "暴力", "色情", "赌博", "毒品", "诈骗", "枪支",
            "fuck", "shit", "damn"
    );

    @Override
    @Transactional
    public CommentVO createComment(Long newsId, Long userId, String content, Long parentId) {
        if (content == null || content.trim().isEmpty()) {
            throw BusinessException.badRequest("评论内容不能为空");
        }

        // 敏感词过滤
        String filtered = content;
        for (String word : SENSITIVE_WORDS) {
            filtered = filtered.replaceAll("(?i)" + Pattern.quote(word), "***");
        }
        boolean containsSensitive = !filtered.equals(content);

        Comment comment = new Comment();
        comment.setNewsId(newsId);
        comment.setUserId(userId);
        comment.setContent(filtered);
        comment.setParentId(parentId != null ? parentId : 0L);
        comment.setStatus(containsSensitive ? 0 : 1);
        commentMapper.insert(comment);

        return toVO(comment);
    }

    @Override
    public Page<CommentVO> listComments(long pageNumber, long pageSize, Long newsId, Integer status) {
        LambdaQueryWrapper<Comment> wrapper = new LambdaQueryWrapper<Comment>()
                .eq(newsId != null, Comment::getNewsId, newsId)
                .eq(status != null, Comment::getStatus, status)
                .orderByDesc(Comment::getCreateTime);

        Page<Comment> page = new Page<>(pageNumber, pageSize);
        Page<Comment> result = commentMapper.selectPage(page, wrapper);

        List<CommentVO> records = result.getRecords().stream().map(this::toVO).toList();
        Page<CommentVO> voPage = new Page<>(pageNumber, pageSize, result.getTotal());
        voPage.setRecords(records);
        return voPage;
    }

    @Override
    @Transactional
    public void approveComment(Long id) {
        Comment comment = commentMapper.selectById(id);
        if (comment == null) {
            throw BusinessException.notFound("评论不存在");
        }
        comment.setStatus(1);
        commentMapper.updateById(comment);
    }

    @Override
    @Transactional
    public void deleteComment(Long id) {
        Comment comment = commentMapper.selectById(id);
        if (comment == null) {
            throw BusinessException.notFound("评论不存在");
        }
        commentMapper.deleteById(id);
    }

    private CommentVO toVO(Comment comment) {
        CommentVO vo = new CommentVO();
        vo.setId(comment.getId());
        vo.setNewsId(comment.getNewsId());
        vo.setUserId(comment.getUserId());
        vo.setContent(comment.getContent());
        vo.setParentId(comment.getParentId());
        vo.setStatus(comment.getStatus());
        vo.setCreateTime(comment.getCreateTime());

        User user = userMapper.selectById(comment.getUserId());
        if (user != null) {
            vo.setUsername(user.getNickname() != null ? user.getNickname() : user.getUsername());
        }
        News news = newsMapper.selectById(comment.getNewsId());
        if (news != null) {
            vo.setNewsTitle(news.getTitle());
        }
        return vo;
    }
}
