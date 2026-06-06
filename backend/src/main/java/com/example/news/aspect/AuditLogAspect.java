package com.example.news.aspect;

import com.example.news.entity.AuditLog;
import com.example.news.mapper.AuditLogMapper;
import com.example.news.security.LoginUserDetails;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Pointcut;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;



@Slf4j
@Aspect
@Component
@RequiredArgsConstructor
public class AuditLogAspect {

    private final AuditLogMapper auditLogMapper;
    private final ObjectMapper objectMapper;

    @Pointcut("execution(* com.example.news.controller..*(..))")
    public void controllerPointcut() {
    }

    @Around("controllerPointcut()")
    public Object aroundController(ProceedingJoinPoint joinPoint) throws Throwable {
        long startTime = System.currentTimeMillis();
        String methodName = joinPoint.getSignature().getName();
        String className = joinPoint.getSignature().getDeclaringTypeName();

        HttpServletRequest request = null;
        try {
            ServletRequestAttributes attributes = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
            if (attributes != null) {
                request = attributes.getRequest();
            }
        } catch (Exception ignored) {
        }

        Object result;
        try {
            result = joinPoint.proceed();
        } catch (Throwable e) {
            saveAuditLog(request, className, methodName, joinPoint.getArgs(),
                    "ERROR: " + e.getMessage(), System.currentTimeMillis() - startTime);
            throw e;
        }

        String responseSummary = result != null ? "success" : "null";
        saveAuditLog(request, className, methodName, joinPoint.getArgs(),
                responseSummary, System.currentTimeMillis() - startTime);

        return result;
    }

    private void saveAuditLog(HttpServletRequest request, String className, String methodName,
                              Object[] args, String responseSummary, long costTime) {
        try {
            Authentication auth = SecurityContextHolder.getContext().getAuthentication();
            Long userId = null;
            String username = "anonymous";
            if (auth != null && auth.getPrincipal() instanceof LoginUserDetails userDetails) {
                userId = userDetails.getUserId();
                username = userDetails.getUsername();
            }

            String module = className.contains("AuthController") ? "auth" :
                    className.contains("NewsController") ? "news" :
                    className.contains("UserController") ? "user" :
                    className.contains("RoleController") ? "role" :
                    className.contains("CategoryController") ? "category" :
                    className.contains("CommentController") ? "comment" :
                    className.contains("DashboardController") ? "dashboard" : "system";

            String action = methodName.startsWith("create") || methodName.startsWith("register") ? "CREATE" :
                    methodName.startsWith("update") || methodName.startsWith("change") ? "UPDATE" :
                    methodName.startsWith("delete") ? "DELETE" :
                    methodName.equals("login") ? "LOGIN" :
                    methodName.equals("logout") ? "LOGOUT" : "QUERY";

            String requestParams = args != null && args.length > 0 ?
                    objectMapper.writeValueAsString(args[0]) : "";

            AuditLog logEntry = new AuditLog();
            logEntry.setUserId(userId);
            logEntry.setUsername(username);
            logEntry.setModule(module);
            logEntry.setAction(action);
            logEntry.setRequestParams(requestParams.length() > 1000 ?
                    requestParams.substring(0, 1000) : requestParams);
            logEntry.setResponseResult(responseSummary.length() > 500 ?
                    responseSummary.substring(0, 500) : responseSummary);
            logEntry.setCostTime(costTime);

            if (request != null) {
                logEntry.setIp(getRealIp(request));
                logEntry.setUserAgent(request.getHeader("User-Agent"));
            }

            auditLogMapper.insert(logEntry);
        } catch (Exception e) {
            log.warn("记录操作日志失败: {}", e.getMessage());
        }
    }

    private String getRealIp(HttpServletRequest request) {
        String ip = request.getHeader("X-Forwarded-For");
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("X-Real-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getRemoteAddr();
        }
        return ip != null && ip.contains(",") ? ip.split(",")[0].trim() : ip;
    }
}
