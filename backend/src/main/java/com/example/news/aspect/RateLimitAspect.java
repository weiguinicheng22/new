package com.example.news.aspect;

import com.example.news.annotation.RateLimit;
import com.example.news.common.BusinessException;
import com.example.news.security.LoginUserDetails;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.util.concurrent.TimeUnit;

@Slf4j
@Aspect
@Component
@ConditionalOnProperty(name = "app.redis.enabled", havingValue = "true", matchIfMissing = true)
@RequiredArgsConstructor
public class RateLimitAspect {

    private final RedisTemplate<String, Object> redisTemplate;

    @Around("@annotation(rateLimit)")
    public Object around(ProceedingJoinPoint joinPoint, RateLimit rateLimit) throws Throwable {
        String key = resolveKey(joinPoint, rateLimit);

        Long current = redisTemplate.opsForValue().increment(key);
        if (current == null) return joinPoint.proceed();

        // Set expiration on first request
        if (current == 1) {
            redisTemplate.expire(key, rateLimit.period(), rateLimit.timeUnit());
        }

        if (current > rateLimit.limit()) {
            log.warn("Rate limit exceeded: key={}, limit={}, current={}", key, rateLimit.limit(), current);
            throw new BusinessException(429, "请求过于频繁，请稍后再试");
        }

        return joinPoint.proceed();
    }

    private String resolveKey(ProceedingJoinPoint joinPoint, RateLimit limit) {
        if (!limit.key().isEmpty()) {
            return "rate:" + limit.key();
        }

        MethodSignature signature = (MethodSignature) joinPoint.getSignature();
        String methodKey = signature.getDeclaringTypeName() + "." + signature.getName();

        // Attach user identifier if available
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        String userId = "anonymous";
        if (auth != null && auth.getPrincipal() instanceof LoginUserDetails userDetails) {
            userId = userDetails.getUserId().toString();
        } else {
            // Fall back to IP
            try {
                ServletRequestAttributes attrs = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
                if (attrs != null) {
                    HttpServletRequest req = attrs.getRequest();
                    userId = req.getRemoteAddr();
                }
            } catch (Exception ignored) {}
        }

        return "rate:" + methodKey + ":" + userId;
    }
}
