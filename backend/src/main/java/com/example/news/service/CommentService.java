package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.CommentVO;

public interface CommentService {

    Page<CommentVO> listComments(long page, long pageSize, Long newsId, Integer status);

    CommentVO createComment(Long newsId, Long userId, String content, Long parentId);

    void approveComment(Long id);

    void deleteComment(Long id);
}
