package com.example.news.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class UserVO {

    private Long id;
    private String username;
    private String nickname;
    private String email;
    private String phone;
    private String avatar;
    private Integer status;
    private List<String> roles;
    private List<Long> roleIds;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
