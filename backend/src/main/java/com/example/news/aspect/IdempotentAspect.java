package com.example.news.aspect;

import com.example.news.annotation.Idempotent;
import com.example.news.common.BusinessException;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.util.concurrent.TimeUnit;

@Slf4j
@Aspect
@Component
@ConditionalOnProperty(name = "app.redis.enabled", havingValue = "true", matchIfMissing = true)
@RequiredArgsConstructor
public class IdempotentAspect {

    private static final String IDEMPOTENT_PREFIX = "idempotent:";

    private final RedisTemplate<String, Object> redisTemplate;

    @Around("@annotation(idempotent)")
    public Object around(ProceedingJoinPoint joinPoint, Idempotent idempotent) throws Throwable {
        ServletRequestAttributes attrs = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
        if (attrs == null) return joinPoint.proceed();

        HttpServletRequest request = attrs.getRequest();
        String token = request.getHeader(idempotent.header());

        if (token == null || token.isEmpty()) {
            throw new BusinessException(400, "缺少幂等Token");
        }

        String key = IDEMPOTENT_PREFIX + token;

        // SET key "1" NX EX ttl — returns true only if key didn't exist
        Boolean acquired = redisTemplate.opsForValue().setIfAbsent(key, "1", idempotent.ttl(), TimeUnit.SECONDS);

        if (Boolean.FALSE.equals(acquired)) {
            log.warn("Duplicate request detected: token={}", token);
            throw new BusinessException(409, "请勿重复提交");
        }

        try {
            return joinPoint.proceed();
        } catch (Throwable e) {
            // On failure, remove the token so client can retry with the same token
            redisTemplate.delete(key);
            throw e;
        }
    }
}
