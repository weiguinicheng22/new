package com.example.news.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class NewsVO {

    private Long id;
    private String title;
    private String content;
    private String summary;
    private String coverUrl;
    private Long categoryId;
    private String categoryName;
    private Long authorId;
    private String authorName;
    private String status;
    private String rejectReason;
    private Long viewCount;
    private Integer isTop;
    private LocalDateTime publishTime;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
