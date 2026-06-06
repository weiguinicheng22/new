package com.example.news.controller;

import com.example.news.common.Result;
import com.example.news.dto.PermissionVO;
import com.example.news.service.PermissionService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "权限管理", description = "权限树查询")
@RestController
@RequestMapping("/api/permissions")
@RequiredArgsConstructor
public class PermissionController {

    private final PermissionService permissionService;

    @Operation(summary = "权限树")
    @GetMapping("/tree")
    @PreAuthorize("hasAnyAuthority('role:page', 'role:assign_perm')")
    public Result<List<PermissionVO>> tree() {
        return Result.success(permissionService.getPermissionTree());
    }

    @Operation(summary = "角色已有权限")
    @GetMapping("/role/{roleId}")
    @PreAuthorize("hasAuthority('role:page')")
    public Result<List<PermissionVO>> byRole(@PathVariable Long roleId) {
        return Result.success(permissionService.getPermissionsByRoleId(roleId));
    }
}
