package com.example.news.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class NewsCreateRequest {

    @NotBlank(message = "标题不能为空")
    @Size(max = 200, message = "标题最长200字符")
    private String title;

    private String content;
    private String summary;
    private String coverUrl;
    private Long categoryId;
    private String status;
    private Boolean isTop;
}
