package com.example.news.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.PageResult;
import com.example.news.common.Result;
import com.example.news.dto.RoleCreateRequest;
import com.example.news.dto.RoleUpdateRequest;
import com.example.news.dto.RoleVO;
import com.example.news.service.RoleService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "角色管理", description = "角色CRUD、权限配置")
@RestController
@RequestMapping("/api/roles")
@RequiredArgsConstructor
public class RoleController {

    private final RoleService roleService;

    @Operation(summary = "角色列表")
    @GetMapping
    @PreAuthorize("hasAuthority('role:page')")
    public Result<PageResult<RoleVO>> list(
            @RequestParam(defaultValue = "1") long page,
            @RequestParam(defaultValue = "10") long pageSize) {
        Page<RoleVO> result = roleService.listRoles(page, pageSize);
        return Result.success(PageResult.of(result.getRecords(), result.getTotal(), page, pageSize));
    }

    @Operation(summary = "全部角色")
    @GetMapping("/all")
    @PreAuthorize("hasAnyAuthority('role:page', 'user:create', 'user:update')")
    public Result<List<RoleVO>> all() {
        return Result.success(roleService.getAllRoles());
    }

    @Operation(summary = "角色详情")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('role:page')")
    public Result<RoleVO> getById(@PathVariable Long id) {
        return Result.success(roleService.getRoleById(id));
    }

    @Operation(summary = "创建角色")
    @PostMapping
    @PreAuthorize("hasAuthority('role:create')")
    public Result<RoleVO> create(@Valid @RequestBody RoleCreateRequest request) {
        return Result.success("创建成功", roleService.createRole(request));
    }

    @Operation(summary = "更新角色")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('role:update')")
    public Result<RoleVO> update(@PathVariable Long id, @Valid @RequestBody RoleUpdateRequest request) {
        return Result.success("更新成功", roleService.updateRole(id, request));
    }

    @Operation(summary = "删除角色")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('role:delete')")
    public Result<Void> delete(@PathVariable Long id) {
        roleService.deleteRole(id);
        return Result.message("删除成功");
    }
}
