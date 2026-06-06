package com.example.news.annotation;

import java.lang.annotation.*;

/** Marks a method as idempotent — prevents duplicate submissions via a token mechanism. */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface Idempotent {

    /** Header name that carries the idempotent token. */
    String header() default "X-Idempotent-Token";

    /** Token expiration in seconds. */
    long ttl() default 300;
}
