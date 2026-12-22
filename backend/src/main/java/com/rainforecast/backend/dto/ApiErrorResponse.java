package com.rainforecast.backend.dto;

public record ApiErrorResponse(
        int status,
        String error,
        String message,
        String timestamp
) {}