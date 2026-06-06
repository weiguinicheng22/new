package com.example.news.controller;

import com.example.news.common.Result;
import com.example.news.dto.CaptchaVO;
import com.example.news.dto.ChangePasswordRequest;
import com.example.news.dto.LoginRequest;
import com.example.news.dto.LoginResponse;
import com.example.news.dto.RefreshTokenRequest;
import com.example.news.dto.RegisterRequest;
import com.example.news.security.LoginUserDetails;
import com.example.news.service.AuthService;
import com.example.news.service.UserService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@Tag(name = "认证管理", description = "登录、注册、Token刷新、验证码")
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;
    private final UserService userService;

    @Operation(summary = "用户登录")
    @PostMapping("/login")
    public Result<LoginResponse> login(@Valid @RequestBody LoginRequest request) {
        LoginResponse response = authService.login(request);
        return Result.success("登录成功", response);
    }

    @Operation(summary = "用户注册")
    @PostMapping("/register")
    public Result<Void> register(@Valid @RequestBody RegisterRequest request) {
        authService.register(request);
        return Result.message("注册成功");
    }

    @Operation(summary = "刷新Token")
    @PostMapping("/refresh")
    public Result<LoginResponse> refreshToken(@Valid @RequestBody RefreshTokenRequest request) {
        LoginResponse response = authService.refreshToken(request);
        return Result.success(response);
    }

    @Operation(summary = "获取验证码")
    @GetMapping("/captcha")
    public Result<CaptchaVO> getCaptcha() {
        CaptchaVO captcha = authService.generateCaptcha();
        return Result.success(captcha);
    }

    @Operation(summary = "用户登出")
    @PostMapping("/logout")
    public Result<Void> logout(@AuthenticationPrincipal LoginUserDetails user) {
        if (user != null) {
            authService.logout(user.getUserId());
        }
        return Result.message("已登出");
    }

    @Operation(summary = "获取当前用户信息")
    @GetMapping("/me")
    public Result<LoginResponse.UserInfo> currentUser(@AuthenticationPrincipal LoginUserDetails user) {
        if (user == null) {
            return Result.unauthorized("未登录");
        }
        LoginResponse.UserInfo info = LoginResponse.UserInfo.builder()
                .id(user.getUserId())
                .username(user.getUsername())
                .nickname(user.getNickname())
                .avatar(null)
                .roles(user.getRoles())
                .permissions(user.getPermissions())
                .build();
        return Result.success(info);
    }

    @Operation(summary = "修改密码")
    @PutMapping("/password")
    public Result<Void> changePassword(@AuthenticationPrincipal LoginUserDetails user,
                                       @Valid @RequestBody ChangePasswordRequest request) {
        userService.changePassword(user.getUserId(), request.getOldPassword(), request.getNewPassword());
        return Result.message("密码修改成功");
    }
}
