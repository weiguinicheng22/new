package com.example.news.common;

/**
 * Input validation utilities — XSS sanitization and SQL injection detection.
 */
public final class InputValidator {

    private InputValidator() {
    }

    // ── XSS Defense ────────────────────────────────────────────────

    /** Strip all HTML tags and event handler attributes from input. */
    public static String sanitizeHtml(String input) {
        if (input == null) return null;
        String cleaned = input;
        // Remove script/iframe/embed/object/applet/meta/link/style tags (with content)
        cleaned = cleaned.replaceAll("(?i)<\\s*/?\\s*(script|iframe|embed|object|applet|meta|link|style|frame)[^>]*>.*?<\\s*/\\s*(script|iframe|embed|object|applet|meta|link|style|frame)\\s*>", "");
        // Remove self-closing dangerous tags
        cleaned = cleaned.replaceAll("(?i)<\\s*/?\\s*(script|iframe|embed|object|applet|meta|link|style|frame)[^>]*/?\\s*>", "");
        // Remove event handler attributes (onclick, onload, onerror, etc.)
        cleaned = cleaned.replaceAll("(?i)\\s+on\\w+\\s*=\\s*\"[^\"]*\"", "");
        cleaned = cleaned.replaceAll("(?i)\\s+on\\w+\\s*=\\s*'[^']*'", "");
        // Remove any remaining tags
        cleaned = cleaned.replaceAll("(?i)<[^>]*>", "");
        return cleaned;
    }

    /** Detect javascript:/data:/vbscript: protocol URIs. */
    public static boolean hasDangerousProtocol(String input) {
        if (input == null) return false;
        return input.toLowerCase().matches(".*\\b(javascript|data|vbscript)\\s*:.*");
    }

    /** Decode common HTML numeric entities (&#xx; &#xxx;). */
    public static String decodeHtmlEntities(String input) {
        if (input == null) return null;
        return input.replaceAll("&#x?[0-9a-fA-F]+;", "");
    }

    // ── SQL Injection Detection ────────────────────────────────────

    /** Heuristic check for SQL injection patterns. Not a substitute for parameterized queries. */
    public static boolean containsSqlInjectionPattern(String input) {
        if (input == null) return false;
        String lower = input.toLowerCase();
        return lower.matches(".*(['\"].*\\b(or|and|union|select|insert|delete|update|drop|alter|exec|sleep|benchmark)\\b.*).*")
                || lower.contains("'--")
                || lower.contains(";--");
    }

    // ── Convenience ─────────────────────────────────────────────────

    /** Full clean: decode entities, then sanitize HTML. */
    public static String deepClean(String input) {
        return sanitizeHtml(decodeHtmlEntities(input));
    }

    /** Validate that input is safe — no XSS payloads, no SQL injection patterns. */
    public static boolean isSafe(String input) {
        if (input == null) return true;
        String cleaned = deepClean(input);
        if (!cleaned.equals(sanitizeHtml(input))) return false; // entities decoded revealed malicious content
        if (hasDangerousProtocol(input)) return false;
        if (containsSqlInjectionPattern(input)) return false;
        return true;
    }
}
