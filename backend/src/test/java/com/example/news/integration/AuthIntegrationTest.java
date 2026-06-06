package com.example.news.integration;

import com.example.news.dto.LoginRequest;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@DisplayName("Auth Integration — 认证模块全链路")
class AuthIntegrationTest extends AbstractIntegrationTest {

    @Autowired
    private ObjectMapper objectMapper;

    @Nested
    @DisplayName("登录")
    class LoginTests {

        @Test
        @DisplayName("正常登录 → 返回 Token + 用户信息")
        void shouldLoginSuccessfully() throws Exception {
            LoginRequest req = new LoginRequest();
            req.setUsername("admin");
            req.setPassword("admin123");

            mockMvc.perform(post("/api/auth/login")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(objectMapper.writeValueAsString(req)))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.code").value(200))
                    .andExpect(jsonPath("$.data.token").isNotEmpty())
                    .andExpect(jsonPath("$.data.user.username").value("admin"))
                    .andExpect(jsonPath("$.data.user.roles").isArray());
        }

        @Test
        @DisplayName("错误密码 → 401")
        void shouldRejectWrongPassword() throws Exception {
            LoginRequest req = new LoginRequest();
            req.setUsername("admin");
            req.setPassword("wrongpassword");

            mockMvc.perform(post("/api/auth/login")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(objectMapper.writeValueAsString(req)))
                    .andExpect(status().isUnauthorized());
        }

        @Test
        @DisplayName("空用户名 → 400 参数校验失败")
        void shouldRejectEmptyUsername() throws Exception {
            mockMvc.perform(post("/api/auth/login")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"username\":\"\",\"password\":\"admin123\"}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        @DisplayName("不存在用户 → 401")
        void shouldRejectNonExistentUser() throws Exception {
            LoginRequest req = new LoginRequest();
            req.setUsername("nonexistent");
            req.setPassword("admin123");

            mockMvc.perform(post("/api/auth/login")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(objectMapper.writeValueAsString(req)))
                    .andExpect(status().isUnauthorized());
        }
    }

    @Nested
    @DisplayName("Token 刷新")
    class TokenRefreshTests {

        @Test
        @DisplayName("有效 RefreshToken → 生成新 Token")
        void shouldRefreshToken() throws Exception {
            LoginRequest req = new LoginRequest();
            req.setUsername("admin");
            req.setPassword("admin123");
            String loginResp = mockMvc.perform(post("/api/auth/login")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content(objectMapper.writeValueAsString(req)))
                    .andReturn().getResponse().getContentAsString();
            String refreshToken = objectMapper.readTree(loginResp).get("data").get("refreshToken").asText();

            mockMvc.perform(post("/api/auth/refresh")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"refreshToken\":\"" + refreshToken + "\"}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.token").isNotEmpty());
        }

        @Test
        @DisplayName("无效 RefreshToken → 401")
        void shouldRejectInvalidRefreshToken() throws Exception {
            mockMvc.perform(post("/api/auth/refresh")
                            .contentType(MediaType.APPLICATION_JSON)
                            .content("{\"refreshToken\":\"invalid-token\"}"))
                    .andExpect(status().isUnauthorized());
        }
    }

    @Nested
    @DisplayName("当前用户")
    class CurrentUserTests {

        @Test
        @DisplayName("已登录 → 返回用户信息")
        void shouldReturnCurrentUser() throws Exception {
            mockMvc.perform(get("/api/auth/me")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data.username").value("admin"))
                    .andExpect(jsonPath("$.data.roles").isArray());
        }

        @Test
        @DisplayName("无 Token → 401")
        void shouldRejectUnauthenticated() throws Exception {
            mockMvc.perform(get("/api/auth/me"))
                    .andExpect(status().isUnauthorized());
        }

        @Test
        @DisplayName("错误 Token → 401")
        void shouldRejectBadToken() throws Exception {
            mockMvc.perform(get("/api/auth/me")
                            .header("Authorization", "Bearer fake.token.here"))
                    .andExpect(status().isUnauthorized());
        }
    }

    @Nested
    @DisplayName("登出")
    class LogoutTests {

        @Test
        @DisplayName("已登录 → 成功登出")
        void shouldLogoutSuccessfully() throws Exception {
            mockMvc.perform(post("/api/auth/logout")
                            .header("Authorization", "Bearer " + adminToken))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.code").value(200));
        }
    }

    @Nested
    @DisplayName("验证码")
    class CaptchaTests {

        @Test
        @DisplayName("获取验证码 → 返回 key")
        void shouldReturnCaptchaKey() throws Exception {
            mockMvc.perform(get("/api/auth/captcha"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.data").isString());
        }
    }
}
