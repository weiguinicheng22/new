package com.example.news.dto;

import lombok.Data;

import java.util.List;

@Data
public class UserUpdateRequest {

    private String nickname;
    private String email;
    private String phone;
    private String avatar;
    private Integer status;
    private List<Long> roleIds;
}
