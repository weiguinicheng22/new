package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.example.news.common.BusinessException;
import com.example.news.dto.*;
import com.example.news.entity.User;
import com.example.news.mapper.UserMapper;
import com.example.news.security.JwtTokenProvider;
import com.example.news.service.impl.AuthServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("AuthService 单元测试")
class AuthServiceImplTest {

    @Mock UserMapper userMapper;
    @Mock PasswordEncoder passwordEncoder;
    @Mock JwtTokenProvider jwtTokenProvider;
    @Mock RedisTemplate<String, String> redisTemplate;
    @Mock ValueOperations<String, String> valueOps;
    @InjectMocks AuthServiceImpl authService;

    @BeforeEach
    void setUp() {
        lenient().when(redisTemplate.opsForValue()).thenReturn(valueOps);
    }

    @Nested
    @DisplayName("login")
    class LoginTests {

        @Test
        @DisplayName("正常登录")
        void shouldLoginSuccessfully() {
            LoginRequest req = new LoginRequest();
            req.setUsername("admin");
            req.setPassword("admin123");

            var user = TestDataBuilder.createUser(1L, "admin", "encoded_pw", "Admin", 1);
            when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(user);
            when(passwordEncoder.matches("admin123", "encoded_pw")).thenReturn(true);
            when(jwtTokenProvider.generateToken(1L, "admin", List.of("super_admin")))
                    .thenReturn("access_token");
            when(jwtTokenProvider.generateRefreshToken(1L)).thenReturn("refresh_token");
            when(userMapper.selectRoleCodesByUserId(1L)).thenReturn(List.of("super_admin"));
            when(userMapper.selectPermissionsByUserId(1L)).thenReturn(List.of("news:create", "news:delete"));

            LoginResponse result = authService.login(req);

            assertThat(result.getToken()).isEqualTo("access_token");
            assertThat(result.getRefreshToken()).isEqualTo("refresh_token");
            assertThat(result.getUser().getUsername()).isEqualTo("admin");
            assertThat(result.getUser().getRoles()).contains("super_admin");
            assertThat(result.getUser().getPermissions()).contains("news:create", "news:delete");
        }

        @Test
        @DisplayName("用户不存在")
        void shouldThrowWhenUserNotFound() {
            LoginRequest req = new LoginRequest();
            req.setUsername("unknown");
            req.setPassword("pw");

            when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(null);

            assertThatThrownBy(() -> authService.login(req))
                    .isInstanceOf(BusinessException.class)
                    .extracting("code").isEqualTo(401);
        }

        @Test
        @DisplayName("密码错误")
        void shouldThrowWhenWrongPassword() {
            LoginRequest req = new LoginRequest();
            req.setUsername("admin");
            req.setPassword("wrong");

            var user = TestDataBuilder.createUser(1L, "admin", "encoded", "Admin", 1);
            when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(user);
            when(passwordEncoder.matches("wrong", "encoded")).thenReturn(false);

            assertThatThrownBy(() -> authService.login(req))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("AUTH_INVALID_CREDENTIALS");
        }

        @Test
        @DisplayName("账号被禁用")
        void shouldThrowWhenAccountDisabled() {
            LoginRequest req = new LoginRequest();
            req.setUsername("disabled");
            req.setPassword("pw");

            var user = TestDataBuilder.createUser(1L, "disabled", "encoded", "Disabled", 0);
            when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(user);

            assertThatThrownBy(() -> authService.login(req))
                    .isInstanceOf(BusinessException.class)
                    .extracting("code").isEqualTo(403);
        }
    }

    @Nested
    @DisplayName("register")
    class RegisterTests {

        @Test
        @DisplayName("正常注册")
        void shouldRegisterSuccessfully() {
            RegisterRequest req = new RegisterRequest();
            req.setUsername("newuser");
            req.setPassword("123456");
            req.setNickname("New");
            req.setEmail("new@test.com");

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(0L);
            when(passwordEncoder.encode("123456")).thenReturn("encoded");
            when(userMapper.insert(any(User.class))).thenReturn(1);

            assertThatCode(() -> authService.register(req)).doesNotThrowAnyException();
        }

        @Test
        @DisplayName("用户名已存在")
        void shouldThrowWhenUsernameExists() {
            RegisterRequest req = new RegisterRequest();
            req.setUsername("admin");
            req.setPassword("123456");

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(1L);

            assertThatThrownBy(() -> authService.register(req))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("用户名已存在");
        }

        @Test
        @DisplayName("昵称为空时默认使用用户名")
        void shouldDefaultNicknameToUsername() {
            RegisterRequest req = new RegisterRequest();
            req.setUsername("newuser");
            req.setPassword("123456");

            when(userMapper.selectCount(any(LambdaQueryWrapper.class))).thenReturn(0L);
            when(passwordEncoder.encode("123456")).thenReturn("encoded");
            when(userMapper.insert(any(User.class))).thenAnswer(inv -> {
                User u = inv.getArgument(0);
                assertThat(u.getNickname()).isEqualTo("newuser");
                return 1;
            });

            authService.register(req);
        }
    }

    @Nested
    @DisplayName("refreshToken")
    class RefreshTokenTests {

        @Test
        @DisplayName("正常刷新Token")
        void shouldRefreshToken() {
            RefreshTokenRequest req = new RefreshTokenRequest();
            req.setRefreshToken("old_refresh");

            var user = TestDataBuilder.createUser(1L, "admin", "pw", "Admin", 1);
            when(jwtTokenProvider.validateToken("old_refresh")).thenReturn(true);
            when(jwtTokenProvider.getUserId("old_refresh")).thenReturn(1L);
            when(userMapper.selectById(1L)).thenReturn(user);
            when(jwtTokenProvider.generateToken(1L, "admin", List.of())).thenReturn("new_token");
            when(jwtTokenProvider.generateRefreshToken(1L)).thenReturn("new_refresh");
            when(userMapper.selectRoleCodesByUserId(1L)).thenReturn(List.of());
            when(userMapper.selectPermissionsByUserId(1L)).thenReturn(List.of());

            LoginResponse result = authService.refreshToken(req);

            assertThat(result.getToken()).isEqualTo("new_token");
            assertThat(result.getRefreshToken()).isEqualTo("new_refresh");
        }

        @Test
        @DisplayName("RefreshToken过期")
        void shouldThrowWhenRefreshTokenExpired() {
            RefreshTokenRequest req = new RefreshTokenRequest();
            req.setRefreshToken("expired");

            when(jwtTokenProvider.validateToken("expired")).thenReturn(false);

            assertThatThrownBy(() -> authService.refreshToken(req))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("TOKEN_EXPIRED");
        }
    }

    @Test
    @DisplayName("logout 正常执行")
    void shouldLogout() {
        assertThatCode(() -> authService.logout(1L)).doesNotThrowAnyException();
    }

    @Test
    @DisplayName("generateCaptcha 生成并存储验证码")
    void shouldGenerateCaptcha() {
        String key = authService.generateCaptcha();

        assertThat(key).isNotBlank();
        verify(valueOps).set(eq(key), anyString(), eq(5L), any());
    }
}
