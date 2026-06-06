package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.example.news.common.BusinessException;
import com.example.news.dto.CaptchaVO;
import com.example.news.dto.ChangePasswordRequest;
import com.example.news.dto.LoginRequest;
import com.example.news.dto.LoginResponse;
import com.example.news.dto.RefreshTokenRequest;
import com.example.news.dto.RegisterRequest;
import com.example.news.entity.User;
import com.example.news.mapper.UserMapper;
import com.example.news.security.JwtTokenProvider;
import com.example.news.service.AuthService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;

@Slf4j
@Service
public class AuthServiceImpl implements AuthService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtTokenProvider jwtTokenProvider;
    private final RedisTemplate<String, String> redisTemplate;
    private final Map<String, String> captchaCache = new ConcurrentHashMap<>();
    private final Map<String, Long> captchaExpiry = new ConcurrentHashMap<>();

    public AuthServiceImpl(UserMapper userMapper,
                          PasswordEncoder passwordEncoder,
                          JwtTokenProvider jwtTokenProvider,
                          @Autowired(required = false) RedisTemplate<String, String> redisTemplate) {
        this.userMapper = userMapper;
        this.passwordEncoder = passwordEncoder;
        this.jwtTokenProvider = jwtTokenProvider;
        this.redisTemplate = redisTemplate;
    }

    @Override
    public LoginResponse login(LoginRequest request) {
        // 验证码校验
        if (request.getCaptchaKey() != null && !request.getCaptchaKey().isEmpty()) {
            String storedCode = getCaptchaCode(request.getCaptchaKey());
            if (storedCode == null) {
                throw new BusinessException(400, "验证码已过期，请刷新");
            }
            if (request.getCaptchaCode() == null || !storedCode.equalsIgnoreCase(request.getCaptchaCode())) {
                throw new BusinessException(400, "验证码错误");
            }
            removeCaptcha(request.getCaptchaKey());
        }

        User user = userMapper.selectOne(
                new LambdaQueryWrapper<User>()
                        .eq(User::getUsername, request.getUsername())
        );
        if (user == null) {
            throw new BusinessException(401, "AUTH_INVALID_CREDENTIALS");
        }
        if (user.getStatus() == 0) {
            throw new BusinessException(403, "AUTH_ACCOUNT_DISABLED");
        }
        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new BusinessException(401, "AUTH_INVALID_CREDENTIALS");
        }

        List<String> roles = userMapper.selectRoleCodesByUserId(user.getId());
        List<String> permissions = userMapper.selectPermissionsByUserId(user.getId());

        String token = jwtTokenProvider.generateToken(user.getId(), user.getUsername(), roles);
        String refreshToken = jwtTokenProvider.generateRefreshToken(user.getId());

        LoginResponse.UserInfo userInfo = LoginResponse.UserInfo.builder()
                .id(user.getId())
                .username(user.getUsername())
                .nickname(user.getNickname())
                .avatar(user.getAvatar())
                .roles(roles)
                .permissions(permissions)
                .build();

        return LoginResponse.builder()
                .token(token)
                .refreshToken(refreshToken)
                .expire(7200000L)
                .user(userInfo)
                .build();
    }

    @Override
    public LoginResponse refreshToken(RefreshTokenRequest request) {
        if (!jwtTokenProvider.validateToken(request.getRefreshToken())) {
            throw new BusinessException(401, "TOKEN_EXPIRED");
        }

        Long userId = jwtTokenProvider.getUserId(request.getRefreshToken());
        User user = userMapper.selectById(userId);
        if (user == null || user.getStatus() == 0) {
            throw new BusinessException(401, "TOKEN_INVALID");
        }

        List<String> roles = userMapper.selectRoleCodesByUserId(user.getId());
        List<String> permissions = userMapper.selectPermissionsByUserId(user.getId());

        String token = jwtTokenProvider.generateToken(user.getId(), user.getUsername(), roles);
        String newRefreshToken = jwtTokenProvider.generateRefreshToken(user.getId());

        LoginResponse.UserInfo userInfo = LoginResponse.UserInfo.builder()
                .id(user.getId())
                .username(user.getUsername())
                .nickname(user.getNickname())
                .avatar(user.getAvatar())
                .roles(roles)
                .permissions(permissions)
                .build();

        return LoginResponse.builder()
                .token(token)
                .refreshToken(newRefreshToken)
                .expire(7200000L)
                .user(userInfo)
                .build();
    }

    @Override
    public void logout(Long userId) {
        log.info("用户登出: userId={}", userId);
    }

    @Override
    @Transactional
    public void register(RegisterRequest request) {
        Long count = userMapper.selectCount(
                new LambdaQueryWrapper<User>()
                        .eq(User::getUsername, request.getUsername())
        );
        if (count > 0) {
            throw new BusinessException(409, "用户名已存在");
        }

        User user = new User();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setNickname(request.getNickname() != null ? request.getNickname() : request.getUsername());
        user.setEmail(request.getEmail());
        user.setPhone(request.getPhone());
        user.setStatus(1);
        userMapper.insert(user);
    }

    @Override
    public CaptchaVO generateCaptcha() {
        int code = (int) ((Math.random() * 9 + 1) * 10000);
        String captcha = String.valueOf(code);
        String key = UUID.randomUUID().toString().substring(0, 8);
        if (redisTemplate != null) {
            try {
                redisTemplate.opsForValue().set("captcha:" + key, captcha, 5, TimeUnit.MINUTES);
            } catch (Exception e) {
                log.warn("Redis 不可用，使用内存存储验证码: {}", e.getMessage());
                captchaCache.put(key, captcha);
                captchaExpiry.put(key, System.currentTimeMillis() + 300_000);
            }
        } else {
            captchaCache.put(key, captcha);
            captchaExpiry.put(key, System.currentTimeMillis() + 300_000);
        }
        return new CaptchaVO(key, captcha);
    }

    private String getCaptchaCode(String key) {
        if (redisTemplate != null) {
            try {
                return redisTemplate.opsForValue().get("captcha:" + key);
            } catch (Exception e) {
                // fall through to memory cache
            }
        }
        Long expiry = captchaExpiry.get(key);
        if (expiry != null && System.currentTimeMillis() < expiry) {
            return captchaCache.get(key);
        }
        captchaCache.remove(key);
        captchaExpiry.remove(key);
        return null;
    }

    private void removeCaptcha(String key) {
        if (redisTemplate != null) {
            try {
                redisTemplate.delete("captcha:" + key);
            } catch (Exception ignored) { }
        }
        captchaCache.remove(key);
        captchaExpiry.remove(key);
    }
}
