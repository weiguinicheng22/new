package com.example.news.unit;

import com.example.news.common.BusinessException;
import com.example.news.common.GlobalExceptionHandler;
import com.example.news.common.Result;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.validation.BeanPropertyBindingResult;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;

import static org.assertj.core.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("GlobalExceptionHandler 单元测试")
class GlobalExceptionHandlerTest {

    private final GlobalExceptionHandler handler = new GlobalExceptionHandler();

    @Nested
    @DisplayName("handleBusinessException")
    class BusinessExceptionTests {

        @Test
        @DisplayName("处理业务异常")
        void shouldHandleBusinessException() {
            BusinessException ex = BusinessException.badRequest("参数无效");

            Result<Void> result = handler.handleBusinessException(ex);

            assertThat(result.getCode()).isEqualTo(400);
            assertThat(result.getMessage()).isEqualTo("参数无效");
        }

        @Test
        @DisplayName("处理404业务异常")
        void shouldHandleNotFoundBusinessException() {
            Result<Void> result = handler.handleBusinessException(BusinessException.notFound("不存在"));

            assertThat(result.getCode()).isEqualTo(404);
        }
    }

    @Test
    @DisplayName("处理认证异常")
    void shouldHandleAuthenticationException() {
        Result<Void> result = handler.handleAuthenticationException(new BadCredentialsException("bad"));

        assertThat(result.getCode()).isEqualTo(401);
        assertThat(result.getMessage()).contains("认证失败");
    }

    @Test
    @DisplayName("处理权限不足异常")
    void shouldHandleAccessDeniedException() {
        Result<Void> result = handler.handleAccessDeniedException(new AccessDeniedException("no"));

        assertThat(result.getCode()).isEqualTo(403);
        assertThat(result.getMessage()).contains("权限不足");
    }

    @Test
    @DisplayName("处理通用异常")
    void shouldHandleGeneralException() {
        Result<Void> result = handler.handleException(new RuntimeException("内部错误"));

        assertThat(result.getCode()).isEqualTo(500);
        assertThat(result.getMessage()).contains("服务器内部错误");
    }

    @Test
    @DisplayName("处理参数验证异常")
    void shouldHandleValidationException() {
        var bindingResult = new BeanPropertyBindingResult(new Object(), "dto");
        bindingResult.addError(new FieldError("dto", "username", "用户名不能为空"));
        var ex = new MethodArgumentNotValidException(null, bindingResult);

        Result<Void> result = handler.handleValidation(ex);

        assertThat(result.getCode()).isEqualTo(400);
        assertThat(result.getMessage()).contains("username");
    }

    @Test
    @DisplayName("处理IllegalArgumentException")
    void shouldHandleIllegalArgumentException() {
        Result<Void> result = handler.handleIllegalArgument(new IllegalArgumentException("参数不合法"));

        assertThat(result.getCode()).isEqualTo(400);
        assertThat(result.getMessage()).isEqualTo("参数不合法");
    }
}
