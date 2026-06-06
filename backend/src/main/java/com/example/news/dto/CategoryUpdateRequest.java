package com.example.news.dto;

import lombok.Data;

@Data
public class CategoryUpdateRequest {

    private String name;
    private String description;
    private Long parentId;
    private Integer sortOrder;
    private Integer status;
}
