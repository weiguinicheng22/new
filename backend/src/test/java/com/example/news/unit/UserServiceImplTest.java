package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.*;
import com.example.news.entity.User;
import com.example.news.mapper.UserMapper;
import com.example.news.service.impl.UserServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("UserService 单元测试")
class UserServiceImplTest {

    @Mock UserMapper userMapper;
    @Mock PasswordEncoder passwordEncoder;
    @InjectMocks UserServiceImpl userService;

    @Nested
    @DisplayName("listUsers")
    class ListUsersTests {

        @Test
        @DisplayName("正常分页查询")
        void shouldReturnPagedUsers() {
            var user = TestDataBuilder.createUser(1L, "test", "pw", "Test", 1);
            var page = new Page<User>(1, 10, 1);
            page.setRecords(List.of(user));

            when(userMapper.selectPage(any(), any(LambdaQueryWrapper.class))).thenReturn(page);
            when(userMapper.selectRoleCodesByUserId(1L)).thenReturn(List.of("editor"));
            when(userMapper.selectRoleIdsByUserId(1L)).thenReturn(List.of(2L));

            Page<UserVO> result = userService.listUsers(1, 10, null, null);

            assertThat(result.getRecords()).hasSize(1);
            assertThat(result.getRecords().get(0).getUsername()).isEqualTo("test");
        }

        @Test
        @DisplayName("按关键字搜索")
        void shouldSearchByKeyword() {
            when(userMapper.selectPage(any(), any(LambdaQueryWrapper.class)))
                    .thenReturn(new Page<>(1, 10, 0));

            Page<UserVO> result = userService.listUsers(1, 10, "admin", null);
            assertThat(result.getRecords()).isEmpty();
        }

        @Test
        @DisplayName("按状态筛选")
        void shouldFilterByStatus() {
            when(userMapper.selectPage(any(), any(LambdaQueryWrapper.class)))
                    .thenReturn(new Page<>(1, 10, 0));

            Page<UserVO> result = userService.listUsers(1, 10, null, 0);
            assertThat(result.getRecords()).isEmpty();
        }
    }

    @Nested
    @DisplayName("getUserById")
    class GetUserByIdTests {

        @Test
        @DisplayName("正常查询")
        void shouldReturnUser() {
            var user = TestDataBuilder.createUser(1L, "test", "pw", "Test", 1);
            when(userMapper.selectById(1L)).thenReturn(user);
            when(userMapper.selectRoleCodesByUserId(1L)).thenReturn(List.of("editor"));
            when(userMapper.selectRoleIdsByUserId(1L)).thenReturn(List.of(2L));

            UserVO result = userService.getUserById(1L);

            assertThat(result.getUsername()).isEqualTo("test");
            assertThat(result.getRoles()).contains("editor");
        }

        @Test
        @DisplayName("用户不存在抛出异常")
        void shouldThrowWhenNotFound() {
            when(userMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> userService.getUserById(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("用户不存在");
        }
    }

    @Nested
    @DisplayName("createUser")
    class CreateUserTests {

        @Test
        @DisplayName("正常创建用户")
        void shouldCreateUser() {
            UserCreateRequest req = new UserCreateRequest();
            req.setUsername("newuser");
            req.setPassword("123456");
            req.setNickname("New User");
            req.setEmail("new@test.com");
            req.setPhone("13800000001");
            req.setRoleIds(List.of(2L));

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(0L);
            when(passwordEncoder.encode("123456")).thenReturn("encoded_pw");
            when(userMapper.insert(any(User.class))).thenReturn(1);
            doNothing().when(userMapper).insertUserRole(any(), anyLong());
            when(userMapper.selectRoleCodesByUserId(any())).thenReturn(List.of("editor"));
            when(userMapper.selectRoleIdsByUserId(any())).thenReturn(List.of(2L));

            UserVO result = userService.createUser(req);

            assertThat(result.getUsername()).isEqualTo("newuser");
            verify(passwordEncoder).encode("123456");
            verify(userMapper, times(1)).insertUserRole(any(), anyLong());
        }

        @Test
        @DisplayName("用户名重复抛出异常")
        void shouldThrowWhenDuplicateUsername() {
            UserCreateRequest req = new UserCreateRequest();
            req.setUsername("admin");
            req.setPassword("123456");

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(1L);

            assertThatThrownBy(() -> userService.createUser(req))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("用户名已存在");
        }

        @Test
        @DisplayName("无角色创建用户")
        void shouldCreateUserWithoutRoles() {
            UserCreateRequest req = new UserCreateRequest();
            req.setUsername("norole");
            req.setPassword("123456");

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(0L);
            when(passwordEncoder.encode("123456")).thenReturn("encoded_pw");
            when(userMapper.insert(any(User.class))).thenReturn(1);
            when(userMapper.selectRoleCodesByUserId(any())).thenReturn(List.of());
            when(userMapper.selectRoleIdsByUserId(any())).thenReturn(List.of());

            UserVO result = userService.createUser(req);

            assertThat(result.getUsername()).isEqualTo("norole");
            verify(userMapper, never()).insertUserRole(any(), anyLong());
        }
    }

    @Nested
    @DisplayName("updateUser")
    class UpdateUserTests {

        @Test
        @DisplayName("正常更新用户")
        void shouldUpdateUser() {
            var user = TestDataBuilder.createUser(1L, "test", "pw", "Test", 1);
            UserUpdateRequest req = new UserUpdateRequest();
            req.setNickname("Updated");
            req.setRoleIds(List.of(2L, 3L));

            when(userMapper.selectById(1L)).thenReturn(user);
            when(userMapper.updateById(any(User.class))).thenReturn(1);
            when(userMapper.selectRoleCodesByUserId(1L)).thenReturn(List.of("editor", "viewer"));
            when(userMapper.selectRoleIdsByUserId(1L)).thenReturn(List.of(2L, 3L));

            UserVO result = userService.updateUser(1L, req);

            assertThat(result.getNickname()).isEqualTo("Updated");
            verify(userMapper).deleteUserRoles(1L);
            verify(userMapper, times(2)).insertUserRole(eq(1L), anyLong());
        }

        @Test
        @DisplayName("更新不存在的用户抛出异常")
        void shouldThrowWhenNotFound() {
            when(userMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> userService.updateUser(999L, new UserUpdateRequest()))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("用户不存在");
        }
    }

    @Nested
    @DisplayName("deleteUser")
    class DeleteUserTests {

        @Test
        @DisplayName("正常删除用户")
        void shouldDeleteUser() {
            var user = TestDataBuilder.createUser(1L, "editor", "pw", "Editor", 1);
            when(userMapper.selectById(1L)).thenReturn(user);

            assertThatCode(() -> userService.deleteUser(1L)).doesNotThrowAnyException();
            verify(userMapper).deleteUserRoles(1L);
            verify(userMapper).deleteById(1L);
        }

        @Test
        @DisplayName("不能删除超级管理员")
        void shouldNotDeleteSuperAdmin() {
            var admin = TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1);
            when(userMapper.selectById(1L)).thenReturn(admin);

            assertThatThrownBy(() -> userService.deleteUser(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("不能删除超级管理员");
        }

        @Test
        @DisplayName("删除不存在的用户抛出异常")
        void shouldThrowWhenNotFound() {
            when(userMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> userService.deleteUser(999L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("用户不存在");
        }
    }

    @Nested
    @DisplayName("changePassword")
    class ChangePasswordTests {

        @Test
        @DisplayName("正常修改密码")
        void shouldChangePassword() {
            var user = TestDataBuilder.createUser(1L, "test", "old_encoded", "Test", 1);
            when(userMapper.selectById(1L)).thenReturn(user);
            when(passwordEncoder.matches("old", "old_encoded")).thenReturn(true);
            when(passwordEncoder.encode("new")).thenReturn("new_encoded");

            assertThatCode(() -> userService.changePassword(1L, "old", "new"))
                    .doesNotThrowAnyException();
            verify(passwordEncoder).encode("new");
        }

        @Test
        @DisplayName("旧密码不正确抛出异常")
        void shouldThrowWhenWrongOldPassword() {
            var user = TestDataBuilder.createUser(1L, "test", "encoded", "Test", 1);
            when(userMapper.selectById(1L)).thenReturn(user);
            when(passwordEncoder.matches("wrong", "encoded")).thenReturn(false);

            assertThatThrownBy(() -> userService.changePassword(1L, "wrong", "new"))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("旧密码不正确");
        }
    }
}
