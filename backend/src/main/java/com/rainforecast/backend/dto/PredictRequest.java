package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

public record PredictRequest(
        @JsonProperty("hourly_window") List<HourlyForecastRow> hourlyWindow
) {}