package com.example.news.unit;

import com.example.news.common.BusinessException;
import com.example.news.common.PageResult;
import com.example.news.common.Result;
import org.junit.jupiter.api.*;

import java.util.List;

import static org.assertj.core.api.Assertions.*;

@DisplayName("通用工具类 单元测试")
class CommonClassesTest {

    @Nested
    @DisplayName("Result 统一响应")
    class ResultTests {

        @Test
        @DisplayName("success 无参")
        void shouldCreateSuccessResult() {
            Result<Void> r = Result.success();
            assertThat(r.getCode()).isEqualTo(200);
            assertThat(r.getMessage()).isEqualTo("success");
            assertThat(r.getData()).isNull();
            assertThat(r.getTimestamp()).isPositive();
        }

        @Test
        @DisplayName("success 带数据")
        void shouldCreateSuccessWithData() {
            Result<String> r = Result.success("hello");
            assertThat(r.getCode()).isEqualTo(200);
            assertThat(r.getData()).isEqualTo("hello");
        }

        @Test
        @DisplayName("success 自定义消息和数据")
        void shouldCreateSuccessWithMessageAndData() {
            Result<String> r = Result.success("操作成功", "data");
            assertThat(r.getMessage()).isEqualTo("操作成功");
            assertThat(r.getData()).isEqualTo("data");
        }

        @Test
        @DisplayName("message 快捷方法")
        void shouldCreateMessageResult() {
            Result<Void> r = Result.message("已处理");
            assertThat(r.getCode()).isEqualTo(200);
            assertThat(r.getMessage()).isEqualTo("已处理");
        }

        @Test
        @DisplayName("error 带错误码")
        void shouldCreateErrorResult() {
            Result<Void> r = Result.error(5001, "自定义错误");
            assertThat(r.getCode()).isEqualTo(5001);
            assertThat(r.getMessage()).isEqualTo("自定义错误");
        }

        @Test
        @DisplayName("error 默认错误码500")
        void shouldCreateDefaultErrorResult() {
            Result<Void> r = Result.error("服务器错误");
            assertThat(r.getCode()).isEqualTo(500);
        }

        @Test
        @DisplayName("badRequest 400错误")
        void shouldCreateBadRequest() {
            Result<Void> r = Result.badRequest("参数错误");
            assertThat(r.getCode()).isEqualTo(400);
        }

        @Test
        @DisplayName("unauthorized 401错误")
        void shouldCreateUnauthorized() {
            Result<Void> r = Result.unauthorized("未登录");
            assertThat(r.getCode()).isEqualTo(401);
        }

        @Test
        @DisplayName("forbidden 403错误")
        void shouldCreateForbidden() {
            Result<Void> r = Result.forbidden("无权限");
            assertThat(r.getCode()).isEqualTo(403);
        }

        @Test
        @DisplayName("notFound 404错误")
        void shouldCreateNotFound() {
            Result<Void> r = Result.notFound("不存在");
            assertThat(r.getCode()).isEqualTo(404);
        }
    }

    @Nested
    @DisplayName("PageResult 分页响应")
    class PageResultTests {

        @Test
        @DisplayName("empty 空分页")
        void shouldCreateEmptyPageResult() {
            PageResult<String> pr = PageResult.empty(1, 10);
            assertThat(pr.getRecords()).isEmpty();
            assertThat(pr.getTotal()).isEqualTo(0);
            assertThat(pr.getPages()).isEqualTo(0);
        }

        @Test
        @DisplayName("of 正常分页")
        void shouldCreatePageResult() {
            var records = List.of("a", "b", "c");
            PageResult<String> pr = PageResult.of(records, 25, 1, 10);
            assertThat(pr.getRecords()).hasSize(3);
            assertThat(pr.getTotal()).isEqualTo(25);
            assertThat(pr.getPages()).isEqualTo(3);
        }

        @Test
        @DisplayName("pages 向上取整")
        void shouldRoundUpPages() {
            PageResult<String> pr = PageResult.of(List.of("a"), 21, 1, 10);
            assertThat(pr.getPages()).isEqualTo(3);
        }

        @Test
        @DisplayName("总数刚好整除")
        void shouldCalculateExactPages() {
            PageResult<String> pr = PageResult.of(List.of("a"), 30, 1, 10);
            assertThat(pr.getPages()).isEqualTo(3);
        }
    }

    @Nested
    @DisplayName("BusinessException 业务异常")
    class BusinessExceptionTests {

        @Test
        @DisplayName("构造含自定义code")
        void shouldCreateWithCode() {
            BusinessException ex = new BusinessException(4001, "自定义");
            assertThat(ex.getCode()).isEqualTo(4001);
            assertThat(ex.getMessage()).isEqualTo("自定义");
        }

        @Test
        @DisplayName("构造默认code 500")
        void shouldCreateWithDefaultCode() {
            BusinessException ex = new BusinessException("错误");
            assertThat(ex.getCode()).isEqualTo(500);
        }

        @Test
        @DisplayName("badRequest 工厂方法")
        void shouldCreateBadRequest() {
            BusinessException ex = BusinessException.badRequest("参数错误");
            assertThat(ex.getCode()).isEqualTo(400);
        }

        @Test
        @DisplayName("unauthorized 工厂方法")
        void shouldCreateUnauthorized() {
            BusinessException ex = BusinessException.unauthorized("未登录");
            assertThat(ex.getCode()).isEqualTo(401);
        }

        @Test
        @DisplayName("forbidden 工厂方法")
        void shouldCreateForbidden() {
            BusinessException ex = BusinessException.forbidden("无权限");
            assertThat(ex.getCode()).isEqualTo(403);
        }

        @Test
        @DisplayName("notFound 工厂方法")
        void shouldCreateNotFound() {
            BusinessException ex = BusinessException.notFound("不存在");
            assertThat(ex.getCode()).isEqualTo(404);
        }

        @Test
        @DisplayName("conflict 工厂方法")
        void shouldCreateConflict() {
            BusinessException ex = BusinessException.conflict("冲突");
            assertThat(ex.getCode()).isEqualTo(409);
        }
    }
}
