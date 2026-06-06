package com.example.news.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

@Data
@TableName("tb_media")
public class Media implements Serializable {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String fileName;
    private String filePath;
    private Long fileSize;
    private String fileType;
    private Long uploadUserId;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;

    @TableLogic
    private Integer deleted;
}
