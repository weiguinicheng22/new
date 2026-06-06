package com.example.news.service;

import com.example.news.dto.CaptchaVO;
import com.example.news.dto.LoginRequest;
import com.example.news.dto.LoginResponse;
import com.example.news.dto.RefreshTokenRequest;
import com.example.news.dto.RegisterRequest;

public interface AuthService {

    LoginResponse login(LoginRequest request);

    LoginResponse refreshToken(RefreshTokenRequest request);

    void logout(Long userId);

    void register(RegisterRequest request);

    CaptchaVO generateCaptcha();
}
