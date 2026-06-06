package com.example.news.dto;

import lombok.Data;

import java.util.List;

@Data
public class RoleUpdateRequest {

    private String roleName;
    private String description;
    private Integer status;
    private List<Long> permissionIds;
}
