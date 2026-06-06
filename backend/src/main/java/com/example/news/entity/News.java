package com.example.news.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

@Data
@TableName("tb_news")
public class News implements Serializable {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String title;
    private String content;
    private String summary;
    private String coverUrl;
    private Long categoryId;
    private Long authorId;
    private String status;
    private String rejectReason;
    private Long viewCount;
    private Integer isTop;
    private LocalDateTime publishTime;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;

    @TableLogic
    private Integer deleted;

    // 关联字段
    @TableField(exist = false)
    private String categoryName;

    @TableField(exist = false)
    private String authorName;
}
