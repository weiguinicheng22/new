package com.example.news.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class CommentVO {

    private Long id;
    private Long newsId;
    private String newsTitle;
    private Long userId;
    private String username;
    private String content;
    private Long parentId;
    private Integer status;
    private List<CommentVO> replies;
    private LocalDateTime createTime;
}
