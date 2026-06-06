package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.RoleCreateRequest;
import com.example.news.dto.RoleUpdateRequest;
import com.example.news.dto.RoleVO;
import com.example.news.entity.Role;
import com.example.news.mapper.PermissionMapper;
import com.example.news.mapper.RoleMapper;
import com.example.news.service.RoleService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;

@Service
@RequiredArgsConstructor
public class RoleServiceImpl implements RoleService {

    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;

    @Override
    public Page<RoleVO> listRoles(long pageNumber, long pageSize) {
        LambdaQueryWrapper<Role> wrapper = new LambdaQueryWrapper<Role>()
                .orderByAsc(Role::getId);

        Page<Role> page = new Page<>(pageNumber, pageSize);
        Page<Role> result = roleMapper.selectPage(page, wrapper);

        List<RoleVO> records = result.getRecords().stream().map(this::toVO).toList();
        Page<RoleVO> voPage = new Page<>(pageNumber, pageSize, result.getTotal());
        voPage.setRecords(records);
        return voPage;
    }

    @Override
    public List<RoleVO> getAllRoles() {
        return roleMapper.selectList(null).stream().map(this::toVO).toList();
    }

    @Override
    public RoleVO getRoleById(Long id) {
        Role role = roleMapper.selectById(id);
        if (role == null) {
            throw BusinessException.notFound("角色不存在");
        }
        RoleVO vo = toVO(role);
        vo.setPermissionIds(permissionMapper.selectPermissionIdsByRoleId(id));
        return vo;
    }

    @Override
    @Transactional
    public RoleVO createRole(RoleCreateRequest request) {
        Long count = roleMapper.selectCount(
                new LambdaQueryWrapper<Role>().eq(Role::getRoleCode, request.getRoleCode())
        );
        if (count > 0) {
            throw BusinessException.conflict("角色编码已存在");
        }

        Role role = new Role();
        role.setRoleName(request.getRoleName());
        role.setRoleCode(request.getRoleCode());
        role.setDescription(request.getDescription());
        role.setStatus(request.getStatus() != null ? request.getStatus() : 1);
        roleMapper.insert(role);

        if (request.getPermissionIds() != null && !request.getPermissionIds().isEmpty()) {
            for (Long permId : request.getPermissionIds()) {
                roleMapper.insertRolePermission(role.getId(), permId);
            }
        }

        return toVO(role);
    }

    @Override
    @Transactional
    public RoleVO updateRole(Long id, RoleUpdateRequest request) {
        Role role = roleMapper.selectById(id);
        if (role == null) {
            throw BusinessException.notFound("角色不存在");
        }
        if ("super_admin".equals(role.getRoleCode())) {
            throw BusinessException.badRequest("不能修改超级管理员角色");
        }

        if (StringUtils.hasText(request.getRoleName())) role.setRoleName(request.getRoleName());
        if (StringUtils.hasText(request.getDescription())) role.setDescription(request.getDescription());
        if (request.getStatus() != null) role.setStatus(request.getStatus());
        roleMapper.updateById(role);

        if (request.getPermissionIds() != null) {
            roleMapper.deleteRolePermissions(id);
            for (Long permId : request.getPermissionIds()) {
                roleMapper.insertRolePermission(id, permId);
            }
        }

        return toVO(role);
    }

    @Override
    @Transactional
    public void deleteRole(Long id) {
        Role role = roleMapper.selectById(id);
        if (role == null) {
            throw BusinessException.notFound("角色不存在");
        }
        if ("super_admin".equals(role.getRoleCode())) {
            throw BusinessException.badRequest("不能删除超级管理员角色");
        }
        roleMapper.deleteById(id);
    }

    private RoleVO toVO(Role role) {
        RoleVO vo = new RoleVO();
        vo.setId(role.getId());
        vo.setRoleName(role.getRoleName());
        vo.setRoleCode(role.getRoleCode());
        vo.setDescription(role.getDescription());
        vo.setStatus(role.getStatus());
        vo.setCreateTime(role.getCreateTime());
        return vo;
    }
}
