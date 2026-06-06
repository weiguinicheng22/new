package com.example.news.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class AuditLogVO {

    private Long id;
    private Long userId;
    private String username;
    private String module;
    private String action;
    private String requestParams;
    private String responseResult;
    private String ip;
    private String userAgent;
    private Long costTime;
    private LocalDateTime createTime;
}
