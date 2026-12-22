package com.rainforecast.backend.exception;

public class ForecastUnavailableException extends RuntimeException {
    public ForecastUnavailableException(String message) {
        super(message);
    }
}