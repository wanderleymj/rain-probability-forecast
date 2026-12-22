package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record HourlyForecastRow(
        String time,
        @JsonProperty("temperature_2m") double temperature2m,
        @JsonProperty("relative_humidity_2m") double relativeHumidity2m,
        @JsonProperty("dew_point_2m") double dewPoint2m,
        @JsonProperty("surface_pressure") double surfacePressure,
        @JsonProperty("cloud_cover") double cloudCover,
        @JsonProperty("cloud_cover_low") double cloudCoverLow,
        @JsonProperty("cloud_cover_mid") double cloudCoverMid,
        @JsonProperty("cloud_cover_high") double cloudCoverHigh,
        @JsonProperty("wind_speed_10m") double windSpeed10m,
        @JsonProperty("wind_direction_10m") double windDirection10m,
        @JsonProperty("wind_gusts_10m") double windGusts10m,
        double precipitation
) {}