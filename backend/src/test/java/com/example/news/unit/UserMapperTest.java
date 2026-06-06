package com.example.news.unit;

import com.example.news.entity.User;
import com.example.news.mapper.UserMapper;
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
@DisplayName("UserMapper H2 集成测试")
class UserMapperTest {

    @Autowired UserMapper userMapper;

    private User createAndSaveUser(String username) {
        User u = new User();
        u.setUsername(username);
        u.setPassword("encoded_pw");
        u.setNickname(username.toUpperCase());
        u.setEmail(username + "@test.com");
        u.setStatus(1);
        userMapper.insert(u);
        return u;
    }

    @Test
    @DisplayName("插入用户并查询")
    void shouldInsertAndSelect() {
        User u = createAndSaveUser("testuser");

        User found = userMapper.selectById(u.getId());
        assertThat(found).isNotNull();
        assertThat(found.getUsername()).isEqualTo("testuser");
    }

    @Test
    @DisplayName("用户名重复查询")
    void shouldFindByUsername() {
        createAndSaveUser("admin");

        List<User> users = userMapper.selectList(
                new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<User>()
                        .eq(User::getUsername, "admin")
        );
        assertThat(users).hasSize(1);
    }

    @Test
    @DisplayName("逻辑删除")
    void shouldLogicDelete() {
        User u = createAndSaveUser("todelete");
        userMapper.deleteById(u.getId());

        User found = userMapper.selectById(u.getId());
        assertThat(found).isNull();
    }

    @Test
    @DisplayName("更新用户")
    void shouldUpdateUser() {
        User u = createAndSaveUser("toupdate");
        u.setNickname("Updated");
        userMapper.updateById(u);

        User found = userMapper.selectById(u.getId());
        assertThat(found.getNickname()).isEqualTo("Updated");
    }

    @Test
    @DisplayName("分页查询")
    void shouldPaginate() {
        for (int i = 0; i < 15; i++) {
            createAndSaveUser("user" + i);
        }

        var page = new com.baomidou.mybatisplus.extension.plugins.pagination.Page<User>(1, 10);
        var result = userMapper.selectPage(page, null);

        assertThat(result.getRecords().size()).isLessThanOrEqualTo(10);
        assertThat(result.getTotal()).isGreaterThanOrEqualTo(15);
    }
}
