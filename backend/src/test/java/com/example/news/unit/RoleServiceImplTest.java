package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.*;
import com.example.news.entity.Role;
import com.example.news.mapper.PermissionMapper;
import com.example.news.mapper.RoleMapper;
import com.example.news.service.impl.RoleServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("RoleService 单元测试")
class RoleServiceImplTest {

    @Mock RoleMapper roleMapper;
    @Mock PermissionMapper permissionMapper;
    @InjectMocks RoleServiceImpl roleService;

    @Nested
    @DisplayName("listRoles")
    class ListRolesTests {

        @Test
        @DisplayName("正常分页查询")
        void shouldReturnPagedRoles() {
            var role = TestDataBuilder.createRole(1L, "Editor", "editor", 1);
            var page = new Page<Role>(1, 10, 1);
            page.setRecords(List.of(role));

            when(roleMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);

            Page<RoleVO> result = roleService.listRoles(1, 10);

            assertThat(result.getRecords()).hasSize(1);
            assertThat(result.getRecords().get(0).getRoleCode()).isEqualTo("editor");
        }
    }

    @Nested
    @DisplayName("getRoleById")
    class GetRoleByIdTests {

        @Test
        @DisplayName("查询角色含权限")
        void shouldReturnRoleWithPermissions() {
            var role = TestDataBuilder.createRole(1L, "Editor", "editor", 1);
            when(roleMapper.selectById(1L)).thenReturn(role);
            when(permissionMapper.selectPermissionIdsByRoleId(1L)).thenReturn(List.of(1L, 2L));

            RoleVO result = roleService.getRoleById(1L);

            assertThat(result.getRoleCode()).isEqualTo("editor");
            assertThat(result.getPermissionIds()).containsExactly(1L, 2L);
        }

        @Test
        @DisplayName("角色不存在抛出异常")
        void shouldThrowWhenNotFound() {
            when(roleMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> roleService.getRoleById(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("角色不存在");
        }
    }

    @Nested
    @DisplayName("createRole")
    class CreateRoleTests {

        @Test
        @DisplayName("正常创建角色")
        void shouldCreateRole() {
            RoleCreateRequest req = new RoleCreateRequest();
            req.setRoleName("Tester");
            req.setRoleCode("tester");
            req.setPermissionIds(List.of(3L, 4L));

            when(roleMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(0L);
            when(roleMapper.insert(any(Role.class))).thenReturn(1);

            RoleVO result = roleService.createRole(req);

            assertThat(result.getRoleName()).isEqualTo("Tester");
            verify(roleMapper, times(2)).insertRolePermission(any(), anyLong());
        }

        @Test
        @DisplayName("角色编码重复抛出异常")
        void shouldThrowWhenDuplicateCode() {
            RoleCreateRequest req = new RoleCreateRequest();
            req.setRoleName("Test");
            req.setRoleCode("editor");

            when(roleMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(1L);

            assertThatThrownBy(() -> roleService.createRole(req))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("角色编码已存在");
        }
    }

    @Nested
    @DisplayName("updateRole")
    class UpdateRoleTests {

        @Test
        @DisplayName("正常更新角色")
        void shouldUpdateRole() {
            var role = TestDataBuilder.createRole(1L, "Old", "old", 1);
            RoleUpdateRequest req = new RoleUpdateRequest();
            req.setRoleName("Updated");
            req.setPermissionIds(List.of(1L));

            when(roleMapper.selectById(1L)).thenReturn(role);
            when(roleMapper.updateById(any(Role.class))).thenReturn(1);

            RoleVO result = roleService.updateRole(1L, req);

            assertThat(result.getRoleName()).isEqualTo("Updated");
            verify(roleMapper).deleteRolePermissions(1L);
            verify(roleMapper).insertRolePermission(1L, 1L);
        }

        @Test
        @DisplayName("不能修改超级管理员")
        void shouldNotUpdateSuperAdmin() {
            var role = TestDataBuilder.createRole(1L, "Super Admin", "super_admin", 1);
            when(roleMapper.selectById(1L)).thenReturn(role);

            assertThatThrownBy(() -> roleService.updateRole(1L, new RoleUpdateRequest()))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("不能修改超级管理员角色");
        }
    }

    @Nested
    @DisplayName("deleteRole")
    class DeleteRoleTests {

        @Test
        @DisplayName("正常删除角色")
        void shouldDeleteRole() {
            var role = TestDataBuilder.createRole(1L, "Tester", "tester", 1);
            when(roleMapper.selectById(1L)).thenReturn(role);

            assertThatCode(() -> roleService.deleteRole(1L)).doesNotThrowAnyException();
            verify(roleMapper).deleteById(1L);
        }

        @Test
        @DisplayName("不能删除超级管理员")
        void shouldNotDeleteSuperAdmin() {
            var role = TestDataBuilder.createRole(1L, "Super Admin", "super_admin", 1);
            when(roleMapper.selectById(1L)).thenReturn(role);

            assertThatThrownBy(() -> roleService.deleteRole(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("不能删除超级管理员角色");
        }
    }
}
