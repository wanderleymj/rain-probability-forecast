package com.rainforecast.backend.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "external.open-meteo")
public record OpenMeteoProperties(
        String baseUrl,
        double latitude,
        double longitude,
        String timezone,
        String model,
        int connectTimeoutMs,
        int readTimeoutMs
) {}