package com.example.news.unit;

import com.example.news.security.JwtTokenProvider;
import io.jsonwebtoken.JwtException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.Base64;
import java.util.List;

import static org.assertj.core.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("JwtTokenProvider 单元测试")
class JwtTokenProviderTest {

    private JwtTokenProvider jwtTokenProvider;

    private static final String SECRET = "test-secret-key-must-be-at-least-256-bits-long-for-hs256-algorithm!";

    @BeforeEach
    void setUp() {
        jwtTokenProvider = new JwtTokenProvider(SECRET, 7200000L, 604800000L);
    }

    @Test
    @DisplayName("生成Token包含正确claims")
    void shouldGenerateTokenWithCorrectClaims() {
        String token = jwtTokenProvider.generateToken(1L, "admin", List.of("super_admin", "editor"));

        assertThat(token).isNotBlank();
        assertThat(jwtTokenProvider.getUserId(token)).isEqualTo(1L);
        assertThat(jwtTokenProvider.getUsername(token)).isEqualTo("admin");
        assertThat(jwtTokenProvider.getRoles(token)).containsExactly("super_admin", "editor");
    }

    @Test
    @DisplayName("无角色Token正常解析")
    void shouldHandleEmptyRoles() {
        String token = jwtTokenProvider.generateToken(1L, "admin", List.of());

        assertThat(jwtTokenProvider.getRoles(token)).isEmpty();
    }

    @Test
    @DisplayName("生成RefreshToken不包含roles")
    void shouldGenerateRefreshTokenWithoutRoles() {
        String token = jwtTokenProvider.generateRefreshToken(1L);

        assertThat(token).isNotBlank();
        assertThat(jwtTokenProvider.getUserId(token)).isEqualTo(1L);
    }

    @Test
    @DisplayName("validateToken 正常Token返回true")
    void shouldValidateValidToken() {
        String token = jwtTokenProvider.generateToken(1L, "admin", List.of());

        assertThat(jwtTokenProvider.validateToken(token)).isTrue();
    }

    @Test
    @DisplayName("validateToken 伪造Token返回false")
    void shouldRejectFakeToken() {
        String fakeToken = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIiwidXNlcm5hbWUiOiJhZG1pbiJ9.fake";

        assertThat(jwtTokenProvider.validateToken(fakeToken)).isFalse();
    }

    @Test
    @DisplayName("validateToken 空Token返回false")
    void shouldRejectEmptyToken() {
        assertThat(jwtTokenProvider.validateToken("")).isFalse();
    }

    @Test
    @DisplayName("validateToken 错误签名的Token返回false")
    void shouldRejectWrongSignatureToken() {
        JwtTokenProvider otherProvider = new JwtTokenProvider(
                "other-secret-key-at-least-256-bits-long-for-testing-purpose!", 7200000L, 604800000L);
        String token = otherProvider.generateToken(1L, "admin", List.of());

        assertThat(jwtTokenProvider.validateToken(token)).isFalse();
    }

    @Test
    @DisplayName("validateToken null Token返回false")
    void shouldRejectNullToken() {
        assertThat(jwtTokenProvider.validateToken(null)).isFalse();
    }

    @Test
    @DisplayName("getRoles 无roles claim返回空列表")
    void shouldReturnEmptyRolesWhenNoClaim() {
        String token = jwtTokenProvider.generateRefreshToken(1L);

        assertThat(jwtTokenProvider.getRoles(token)).isEmpty();
    }
}
