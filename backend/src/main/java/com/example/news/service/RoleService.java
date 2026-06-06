package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.RoleCreateRequest;
import com.example.news.dto.RoleUpdateRequest;
import com.example.news.dto.RoleVO;

import java.util.List;

public interface RoleService {

    Page<RoleVO> listRoles(long page, long pageSize);

    List<RoleVO> getAllRoles();

    RoleVO getRoleById(Long id);

    RoleVO createRole(RoleCreateRequest request);

    RoleVO updateRole(Long id, RoleUpdateRequest request);

    void deleteRole(Long id);
}
