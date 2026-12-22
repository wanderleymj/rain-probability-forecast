package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OpenMeteoForecastResponse(
        String timezone,
        HourlyData hourly
) {
    @JsonIgnoreProperties(ignoreUnknown = true)
    public record HourlyData(
            List<String> time,
            @JsonProperty("temperature_2m") List<Double> temperature2m,
            @JsonProperty("relative_humidity_2m") List<Double> relativeHumidity2m,
            @JsonProperty("dew_point_2m") List<Double> dewPoint2m,
            @JsonProperty("surface_pressure") List<Double> surfacePressure,
            @JsonProperty("cloud_cover") List<Double> cloudCover,
            @JsonProperty("cloud_cover_low") List<Double> cloudCoverLow,
            @JsonProperty("cloud_cover_mid") List<Double> cloudCoverMid,
            @JsonProperty("cloud_cover_high") List<Double> cloudCoverHigh,
            @JsonProperty("wind_speed_10m") List<Double> windSpeed10m,
            @JsonProperty("wind_direction_10m") List<Double> windDirection10m,
            @JsonProperty("wind_gusts_10m") List<Double> windGusts10m,
            List<Double> precipitation
    ) {}
}