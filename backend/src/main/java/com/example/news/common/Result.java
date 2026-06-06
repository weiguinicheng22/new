package com.example.news.common;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.io.Serializable;
import java.time.Instant;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class Result<T> implements Serializable {

    private int code;
    private String message;
    private T data;
    private long timestamp;

    public static <T> Result<T> success() {
        return new Result<>(200, "success", null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> success(T data) {
        return new Result<>(200, "success", data, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> success(String message, T data) {
        return new Result<>(200, message, data, Instant.now().toEpochMilli());
    }

    public static Result<Void> message(String message) {
        return new Result<>(200, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> error(int code, String message) {
        return new Result<>(code, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> error(String message) {
        return new Result<>(500, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> badRequest(String message) {
        return new Result<>(400, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> unauthorized(String message) {
        return new Result<>(401, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> forbidden(String message) {
        return new Result<>(403, message, null, Instant.now().toEpochMilli());
    }

    public static <T> Result<T> notFound(String message) {
        return new Result<>(404, message, null, Instant.now().toEpochMilli());
    }
}
