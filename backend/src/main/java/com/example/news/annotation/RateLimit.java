package com.example.news.annotation;

import java.lang.annotation.*;
import java.util.concurrent.TimeUnit;

/** Rate limit annotation — Redis-based sliding window / token bucket. */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface RateLimit {

    /** Max requests within the time window. */
    int limit() default 60;

    /** Time window duration. */
    long period() default 60;

    /** Time unit of the period. */
    TimeUnit timeUnit() default TimeUnit.SECONDS;

    /** Key prefix for Redis. Uses method signature by default. */
    String key() default "";
}
