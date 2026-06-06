package com.example.news.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class PermissionVO {

    private Long id;
    private String permName;
    private String permCode;
    private String permType;
    private Long parentId;
    private String path;
    private Integer sortOrder;
    private List<PermissionVO> children;
    private LocalDateTime createTime;
}
