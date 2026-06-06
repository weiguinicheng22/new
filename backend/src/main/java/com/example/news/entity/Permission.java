package com.example.news.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

@Data
@TableName("tb_permission")
public class Permission implements Serializable {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String permName;
    private String permCode;
    private String permType;
    private Long parentId;
    private String path;
    private Integer sortOrder;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;

    @TableLogic
    private Integer deleted;
}
