package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.UserCreateRequest;
import com.example.news.dto.UserUpdateRequest;
import com.example.news.dto.UserVO;

public interface UserService {

    Page<UserVO> listUsers(long page, long pageSize, String keyword, Integer status);

    UserVO getUserById(Long id);

    UserVO createUser(UserCreateRequest request);

    UserVO updateUser(Long id, UserUpdateRequest request);

    void deleteUser(Long id);

    void changePassword(Long userId, String oldPassword, String newPassword);
}
