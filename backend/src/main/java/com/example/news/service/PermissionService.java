package com.example.news.service;

import com.example.news.dto.PermissionVO;

import java.util.List;

public interface PermissionService {

    List<PermissionVO> getPermissionTree();

    List<PermissionVO> getPermissionsByRoleId(Long roleId);
}
