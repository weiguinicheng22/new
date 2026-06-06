package com.example.news.dto;

import lombok.Data;

@Data
public class NewsUpdateRequest {

    private String title;
    private String content;
    private String summary;
    private String coverUrl;
    private Long categoryId;
    private String status;
    private Boolean isTop;
    private String rejectReason;
}
