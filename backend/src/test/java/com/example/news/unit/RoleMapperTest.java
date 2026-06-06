package com.example.news.unit;

import com.example.news.entity.Role;
import com.example.news.mapper.RoleMapper;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

import static org.assertj.core.api.Assertions.*;

@SpringBootTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@ActiveProfiles("test")
@Transactional
@DisplayName("RoleMapper H2 集成测试")
class RoleMapperTest {

    @Autowired RoleMapper roleMapper;

    @Test
    @DisplayName("插入角色并查询")
    void shouldInsertAndSelect() {
        Role r = new Role();
        r.setRoleName("Tester");
        r.setRoleCode("tester");
        r.setStatus(1);
        roleMapper.insert(r);

        Role found = roleMapper.selectById(r.getId());
        assertThat(found).isNotNull();
        assertThat(found.getRoleCode()).isEqualTo("tester");
    }

    @Test
    @DisplayName("按roleCode唯一查询")
    void shouldFindByRoleCode() {
        List<Role> found = roleMapper.selectList(
                new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<Role>()
                        .eq(Role::getRoleCode, "tester")
        );
        assertThat(found.size()).isLessThanOrEqualTo(1);
    }

    @Test
    @DisplayName("逻辑删除角色")
    void shouldLogicDelete() {
        Role r = new Role();
        r.setRoleName("ToDelete");
        r.setRoleCode("to_delete");
        r.setStatus(1);
        roleMapper.insert(r);
        roleMapper.deleteById(r.getId());

        Role found = roleMapper.selectById(r.getId());
        assertThat(found).isNull();
    }

    @Test
    @DisplayName("更新角色")
    void shouldUpdateRole() {
        Role r = new Role();
        r.setRoleName("Old");
        r.setRoleCode("old_role");
        r.setStatus(1);
        roleMapper.insert(r);

        r.setRoleName("Updated");
        roleMapper.updateById(r);

        Role found = roleMapper.selectById(r.getId());
        assertThat(found.getRoleName()).isEqualTo("Updated");
    }

    @Test
    @DisplayName("insertRolePermission 和 deleteRolePermissions")
    void shouldManageRolePermissions() {
        Role r = new Role();
        r.setRoleName("PermTest");
        r.setRoleCode("perm_test");
        r.setStatus(1);
        roleMapper.insert(r);

        roleMapper.insertRolePermission(r.getId(), 1L);
        roleMapper.insertRolePermission(r.getId(), 2L);

        roleMapper.deleteRolePermissions(r.getId());
    }
}
