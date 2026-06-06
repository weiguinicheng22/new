package com.example.news.controller;

import com.example.news.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.UUID;
import java.util.concurrent.TimeUnit;

@Tag(name = "幂等工具", description = "获取幂等Token")
@RestController
@RequestMapping("/api/idempotent")
@ConditionalOnProperty(name = "app.redis.enabled", havingValue = "true", matchIfMissing = true)
@RequiredArgsConstructor
public class IdempotentController {

    private static final String TOKEN_PREFIX = "idempotent:";
    private static final long TOKEN_TTL = 300;

    private final RedisTemplate<String, Object> redisTemplate;

    @Operation(summary = "获取幂等Token")
    @GetMapping("/token")
    public Result<String> getToken() {
        String token = UUID.randomUUID().toString().replace("-", "");
        redisTemplate.opsForValue().set(TOKEN_PREFIX + token, "0", TOKEN_TTL, TimeUnit.SECONDS);
        return Result.success(token);
    }
}
