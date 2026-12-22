package com.rainforecast.backend.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "external.ml-service")
public record MlServiceProperties(
        String baseUrl,
        int connectTimeoutMs,
        int readTimeoutMs
) {}