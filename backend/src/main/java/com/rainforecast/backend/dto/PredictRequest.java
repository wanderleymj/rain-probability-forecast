package com.rainforecast.backend.dto;

import java.util.List;

public record PredictRequest(
        List<HourlyForecastRow> rows
) {}