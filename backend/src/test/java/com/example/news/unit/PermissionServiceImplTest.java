package com.example.news.unit;

import com.example.news.dto.PermissionVO;
import com.example.news.entity.Permission;
import com.example.news.mapper.PermissionMapper;
import com.example.news.service.impl.PermissionServiceImpl;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("PermissionService 单元测试")
class PermissionServiceImplTest {

    @Mock PermissionMapper permissionMapper;
    @InjectMocks PermissionServiceImpl permissionService;

    @Test
    @DisplayName("构建权限树")
    void shouldBuildPermissionTree() {
        var parent = new Permission();
        parent.setId(1L);
        parent.setPermName("新闻管理");
        parent.setPermCode("news");
        parent.setPermType("menu");
        parent.setParentId(0L);
        parent.setSortOrder(1);

        var child = new Permission();
        child.setId(2L);
        child.setPermName("创建新闻");
        child.setPermCode("news:create");
        child.setPermType("button");
        child.setParentId(1L);
        child.setSortOrder(1);

        when(permissionMapper.selectList(isNull()))
                .thenReturn(List.of(parent, child));

        List<PermissionVO> tree = permissionService.getPermissionTree();

        assertThat(tree).hasSize(1);
        assertThat(tree.get(0).getChildren()).hasSize(1);
        assertThat(tree.get(0).getChildren().get(0).getPermCode()).isEqualTo("news:create");
    }

    @Test
    @DisplayName("多层嵌套权限树")
    void shouldBuildMultiLevelTree() {
        var menu = new Permission();
        menu.setId(1L);
        menu.setPermName("系统管理");
        menu.setPermCode("system");
        menu.setPermType("menu");
        menu.setParentId(0L);
        menu.setSortOrder(1);

        var page = new Permission();
        page.setId(2L);
        page.setPermName("用户管理");
        page.setPermCode("user");
        page.setPermType("menu");
        page.setParentId(1L);
        page.setSortOrder(1);

        var btn = new Permission();
        btn.setId(3L);
        btn.setPermName("创建用户");
        btn.setPermCode("user:create");
        btn.setPermType("button");
        btn.setParentId(2L);
        btn.setSortOrder(1);

        when(permissionMapper.selectList(isNull()))
                .thenReturn(List.of(menu, page, btn));

        List<PermissionVO> tree = permissionService.getPermissionTree();

        assertThat(tree).hasSize(1);
        assertThat(tree.get(0).getChildren()).hasSize(1);
        assertThat(tree.get(0).getChildren().get(0).getPermCode()).isEqualTo("user");
    }

    @Test
    @DisplayName("空权限列表")
    void shouldHandleEmptyList() {
        when(permissionMapper.selectList(isNull())).thenReturn(List.of());

        List<PermissionVO> tree = permissionService.getPermissionTree();

        assertThat(tree).isEmpty();
    }

    @Test
    @DisplayName("获取角色权限列表")
    void shouldGetPermissionsByRoleId() {
        var p1 = new Permission();
        p1.setId(1L);
        p1.setPermName("创建新闻");
        p1.setPermCode("news:create");
        p1.setPermType("button");
        p1.setParentId(0L);
        p1.setSortOrder(1);

        var p2 = new Permission();
        p2.setId(2L);
        p2.setPermName("编辑新闻");
        p2.setPermCode("news:edit");
        p2.setPermType("button");
        p2.setParentId(0L);
        p2.setSortOrder(2);

        when(permissionMapper.selectPermissionsByRoleId(1L)).thenReturn(List.of(p1, p2));

        List<PermissionVO> vos = permissionService.getPermissionsByRoleId(1L);

        assertThat(vos).hasSize(2);
        assertThat(vos.get(0).getPermCode()).isEqualTo("news:create");
        assertThat(vos.get(1).getPermCode()).isEqualTo("news:edit");
    }
}
