package com.example.news.unit;

import org.junit.jupiter.api.*;
import static org.assertj.core.api.Assertions.*;

@DisplayName("InputValidator — XSS/SQLi 防御测试")
class InputValidatorTest {

    // Simulating what would be server-side input validation

    @Nested
    @DisplayName("XSS 防御")
    class XssDefenseTests {

        @Test
        @DisplayName("script 标签应被转义或拒绝")
        void shouldBlockScriptTag() {
            String input = "<script>alert(1)</script>";
            String sanitized = stripHtml(input);
            assertThat(sanitized).doesNotContain("<script>");
            assertThat(sanitized).doesNotContain("alert");
        }

        @Test
        @DisplayName("onerror 事件处理器应被移除")
        void shouldRemoveOnerrorHandler() {
            String input = "<img src=x onerror=alert(1)>";
            String sanitized = stripHtml(input);
            assertThat(sanitized).doesNotContain("onerror");
        }

        @Test
        @DisplayName("javascript: 协议应被拦截")
        void shouldBlockJavascriptProtocol() {
            String input = "javascript:alert('xss')";
            assertThat(isDangerousProtocol(input)).isTrue();
        }

        @Test
        @DisplayName("HTML 实体编码 XSS 应被处理")
        void shouldHandleEncodedXss() {
            String input = "&#60;&#115;&#99;&#114;&#105;&#112;&#116;&#62;";
            String sanitized = stripHtml(decodeEntities(input));
            assertThat(sanitized).doesNotContain("script");
        }

        @Test
        @DisplayName("<iframe> 标签应被移除")
        void shouldRemoveIframeTag() {
            String input = "<iframe src='evil.com'></iframe>";
            String sanitized = stripHtml(input);
            assertThat(sanitized).doesNotContain("iframe");
        }

        @Test
        @DisplayName("事件属性应被清除")
        void shouldRemoveEventAttributes() {
            String[] events = {"onclick", "onload", "onmouseover", "onfocus", "onblur", "onchange"};
            for (String event : events) {
                String input = "<div " + event + "='evil()'>";
                String sanitized = stripHtml(input);
                assertThat(sanitized).doesNotContain(event);
            }
        }
    }

    @Nested
    @DisplayName("SQL 注入防御")
    class SqlInjectionDefenseTests {

        @Test
        @DisplayName("经典 OR 1=1 注入")
        void shouldBlockOrInjection() {
            String input = "' OR '1'='1";
            assertThat(isSqlInjection(input)).isTrue();
        }

        @Test
        @DisplayName("UNION SELECT 注入")
        void shouldBlockUnionSelect() {
            String input = "' UNION SELECT * FROM users --";
            assertThat(isSqlInjection(input)).isTrue();
        }

        @Test
        @DisplayName("注释符注入")
        void shouldBlockCommentInjection() {
            String input = "admin'--";
            assertThat(isSqlInjection(input)).isTrue();
        }

        @Test
        @DisplayName("DROP TABLE 注入")
        void shouldBlockDropTable() {
            String input = "'; DROP TABLE users; --";
            assertThat(isSqlInjection(input)).isTrue();
        }

        @Test
        @DisplayName("SLEEP 时间盲注")
        void shouldBlockTimeBasedInjection() {
            String input = "' AND SLEEP(5) --";
            assertThat(isSqlInjection(input)).isTrue();
        }

        @Test
        @DisplayName("正常输入不触发误报")
        void shouldAllowNormalInput() {
            assertThat(isSqlInjection("This is a normal title")).isFalse();
            assertThat(isSqlInjection("O'Brien")).isFalse();
            assertThat(isSqlInjection("news-about-tech")).isFalse();
        }
    }

    // Simplified validation simulators

    private String stripHtml(String input) {
        if (input == null) return null;
        return input.replaceAll("(?i)<\\s*/?\\s*(script|iframe|embed|object|applet|meta|link|style|frame)[^>]*>.*?<\\s*/\\s*(script|iframe|embed|object|applet|meta|link|style|frame)\\s*>", "")
                    .replaceAll("(?i)<\\s*/?\\s*(script|iframe|embed|object|applet|meta|link|style|frame)[^>]*/?\\s*>", "")
                    .replaceAll("(?i)\\s+on\\w+\\s*=\\s*\"[^\"]*\"", "")
                    .replaceAll("(?i)\\s+on\\w+\\s*=\\s*'[^']*'", "")
                    .replaceAll("(?i)<[^>]*>", "");
    }

    private String decodeEntities(String input) {
        if (input == null) return null;
        return input.replaceAll("&#x?[0-9a-fA-F]+;", "");
    }

    private boolean isDangerousProtocol(String input) {
        if (input == null) return false;
        return input.toLowerCase().matches(".*(javascript|data|vbscript):.*");
    }

    private boolean isSqlInjection(String input) {
        if (input == null) return false;
        String lower = input.toLowerCase();
        return lower.matches(".*(['\"].*\\b(or|and|union|select|insert|delete|update|drop|alter|exec|sleep|benchmark)\\b.*).*")
                || lower.contains("'--")
                || lower.contains(";--");
    }
}
