package com.rainforecast.backend.client;

import com.rainforecast.backend.config.OpenMeteoProperties;
import com.rainforecast.backend.dto.OpenMeteoForecastResponse;
import com.rainforecast.backend.exception.ExternalApiException;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.time.Duration;

@Component
public class OpenMeteoClient {

    private static final String HOURLY_VARIABLES = String.join(",",
            "temperature_2m",
            "relative_humidity_2m",
            "dew_point_2m",
            "surface_pressure",
            "cloud_cover",
            "cloud_cover_low",
            "cloud_cover_mid",
            "cloud_cover_high",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "precipitation"
    );

    private final RestClient restClient;
    private final OpenMeteoProperties properties;

    public OpenMeteoClient(OpenMeteoProperties properties) {
        this.properties = properties;

        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofMillis(properties.connectTimeoutMs()));
        factory.setReadTimeout(Duration.ofMillis(properties.readTimeoutMs()));

        this.restClient = RestClient.builder()
                .baseUrl(properties.baseUrl())
                .requestFactory(factory)
                .build();
    }

    public OpenMeteoForecastResponse fetchRecentHourlyForecast() {
        try {
            OpenMeteoForecastResponse response = restClient.get()
                    .uri(uriBuilder -> uriBuilder
                            .path("/v1/forecast")
                            .queryParam("latitude", properties.latitude())
                            .queryParam("longitude", properties.longitude())
                            .queryParam("hourly", HOURLY_VARIABLES)
                            .queryParam("models", properties.model())
                            .queryParam("timezone", properties.timezone())
                            .queryParam("temperature_unit", "celsius")
                            .queryParam("wind_speed_unit", "kmh")
                            .queryParam("precipitation_unit", "mm")
                            .queryParam("past_hours", 4)
                            .queryParam("forecast_hours", 1)
                            .build())
                    .retrieve()
                    .body(OpenMeteoForecastResponse.class);

            if (response == null || response.hourly() == null || response.hourly().time() == null) {
                throw new ExternalApiException("Open-Meteo returned an empty or invalid hourly payload");
            }
            return response;
        } catch (RestClientException ex) {
            throw new ExternalApiException("Failed to fetch forecast data from Open-Meteo", ex);
        }
    }
}