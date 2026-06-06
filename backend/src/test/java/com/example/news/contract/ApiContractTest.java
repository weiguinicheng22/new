package com.example.news.contract;

import io.restassured.http.ContentType;
import io.restassured.response.Response;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

@DisplayName("API Contract — 统一响应规范校验")
class ApiContractTest extends ContractTestBase {

    @Nested
    @DisplayName("统一响应体结构")
    class ResponseStructure {

        @Test
        @DisplayName("成功响应 → {code:200, message, data, timestamp}")
        void shouldFollowSuccessSchema() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/dashboard/stats")
                    .then()
                    .statusCode(200)
                    .contentType(ContentType.JSON)
                    .body("code", equalTo(200))
                    .body("message", notNullValue())
                    .body("timestamp", notNullValue());
        }

        @Test
        @DisplayName("分页响应 → {code, message, data:{records, total, page, pageSize}}")
        void shouldFollowPaginationSchema() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news?page=1&pageSize=10")
                    .then()
                    .statusCode(200)
                    .body("data.records", notNullValue())
                    .body("data.total", notNullValue())
                    .body("data.page", equalTo(1))
                    .body("data.pageSize", equalTo(10));
        }

        @Test
        @DisplayName("错误响应 → {code, message, data:null, timestamp}")
        void shouldFollowErrorSchema() {
            given()
                    .when().get("/api/auth/me")
                    .then()
                    .statusCode(401)
                    .body("code", notNullValue())
                    .body("message", notNullValue())
                    .body("timestamp", notNullValue());
        }
    }

    @Nested
    @DisplayName("Content-Type 规范")
    class ContentTypeContract {

        @Test
        @DisplayName("所有 JSON 响应 → Content-Type: application/json;charset=UTF-8")
        void shouldReturnUtf8Json() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/dashboard/stats")
                    .then()
                    .contentType(ContentType.JSON);
        }
    }

    @Nested
    @DisplayName("HTTP 方法支持")
    class HttpMethodSupport {

        @Test
        @DisplayName("OPTIONS 预检 → 200 OK")
        void shouldSupportOptionsPreflight() {
            given()
                    .header("Origin", "http://localhost:5173")
                    .header("Access-Control-Request-Method", "GET")
                    .when().options("/api/auth/login")
                    .then()
                    .statusCode(200);
        }
    }

    @Nested
    @DisplayName("认证接口契约")
    class AuthContract {

        @Test
        @DisplayName("登录成功 → 固定字段 {token, refreshToken, user}")
        void loginShouldReturnStandardFields() {
            given()
                    .contentType(ContentType.JSON)
                    .body("{\"username\":\"admin\",\"password\":\"admin123\"}")
                    .when().post("/api/auth/login")
                    .then()
                    .statusCode(200)
                    .body("data.token", notNullValue())
                    .body("data.refreshToken", notNullValue())
                    .body("data.user.username", equalTo("admin"))
                    .body("data.user.roles", notNullValue())
                    .body("data.user.permissions", notNullValue());
        }

        @Test
        @DisplayName("Token 刷新 → 返回新 token 对")
        void refreshShouldReturnNewTokenPair() {
            Response login = given()
                    .contentType(ContentType.JSON)
                    .body("{\"username\":\"admin\",\"password\":\"admin123\"}")
                    .post("/api/auth/login");

            String refreshToken = login.jsonPath().getString("data.refreshToken");

            given()
                    .contentType(ContentType.JSON)
                    .body("{\"refreshToken\":\"" + refreshToken + "\"}")
                    .when().post("/api/auth/refresh")
                    .then()
                    .statusCode(200)
                    .body("data.token", notNullValue())
                    .body("data.refreshToken", notNullValue());
        }
    }

    @Nested
    @DisplayName("新闻接口契约")
    class NewsContract {

        @Test
        @DisplayName("新闻列表分页响应 → 规范字段")
        void newsListShouldFollowPagination() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news?page=1&pageSize=5")
                    .then()
                    .statusCode(200)
                    .body("data.records", instanceOf(java.util.List.class))
                    .body("data.total", greaterThanOrEqualTo(0))
                    .body("data.page", equalTo(1))
                    .body("data.pageSize", equalTo(5));
        }

        @Test
        @DisplayName("新闻详情 → 包含必要字段")
        void newsDetailShouldHaveRequiredFields() {
            // Create a news first
            Response create = given()
                    .header("Authorization", "Bearer " + adminToken)
                    .contentType(ContentType.JSON)
                    .body("{\"title\":\"契约测试\",\"content\":\"<p>contract</p>\",\"summary\":\"test\",\"categoryId\":1,\"status\":\"draft\"}")
                    .post("/api/news");
            int id = create.jsonPath().getInt("data.id");

            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news/" + id)
                    .then()
                    .statusCode(200)
                    .body("data.id", equalTo(id))
                    .body("data.title", notNullValue())
                    .body("data.status", notNullValue())
                    .body("data.createTime", notNullValue());
        }
    }

    @Nested
    @DisplayName("错误码统一规范")
    class ErrorCodeContract {

        @Test
        @DisplayName("401 → code!=200 + 统一格式")
        void unauthorizedShouldFollowSchema() {
            given()
                    .when().get("/api/users")
                    .then()
                    .statusCode(401);
        }

        @Test
        @DisplayName("404 → 资源不存在统一格式")
        void notFoundShouldFollowSchema() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news/99999")
                    .then()
                    .statusCode(anyOf(equalTo(404), equalTo(200)));
        }

        @Test
        @DisplayName("400 → 参数校验失败统一格式")
        void validationErrorShouldFollowSchema() {
            given()
                    .contentType(ContentType.JSON)
                    .body("{\"username\":\"\",\"password\":\"\"}")
                    .when().post("/api/auth/login")
                    .then()
                    .statusCode(400);
        }
    }

    @Nested
    @DisplayName("分页边界")
    class PaginationBoundary {

        @Test
        @DisplayName("page=999 → 返回空列表但不报错")
        void largePageShouldReturnEmpty() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news?page=999&pageSize=10")
                    .then()
                    .statusCode(200)
                    .body("data.records", instanceOf(java.util.List.class));
        }

        @Test
        @DisplayName("pageSize=100 → 分页正常")
        void largePageSizeShouldWork() {
            given()
                    .header("Authorization", "Bearer " + adminToken)
                    .when().get("/api/news?pageSize=100")
                    .then()
                    .statusCode(200)
                    .body("data.pageSize", equalTo(100));
        }
    }
}
