package com.rainforecast.backend.service;

import com.rainforecast.backend.client.MlApiClient;
import com.rainforecast.backend.client.OpenMeteoClient;
import com.rainforecast.backend.dto.HourlyForecastRow;
import com.rainforecast.backend.dto.OpenMeteoForecastResponse;
import com.rainforecast.backend.dto.PredictRequest;
import com.rainforecast.backend.dto.PredictResponse;
import com.rainforecast.backend.dto.RainProbabilityResponse;
import com.rainforecast.backend.exception.ExternalApiException;
import com.rainforecast.backend.exception.ForecastUnavailableException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicReference;

@Service
public class RainForecastService {

    private static final Logger log = LoggerFactory.getLogger(RainForecastService.class);
    private static final ZoneId BOGOTA_ZONE = ZoneId.of("America/Bogota");
    private static final int MIN_REQUIRED_HOURS = 4;

    private final OpenMeteoClient openMeteoClient;
    private final MlApiClient mlApiClient;
    private final AtomicReference<RainProbabilityResponse> latestSnapshot = new AtomicReference<>();

    public RainForecastService(OpenMeteoClient openMeteoClient, MlApiClient mlApiClient) {
        this.openMeteoClient = openMeteoClient;
        this.mlApiClient = mlApiClient;
    }

    public RainProbabilityResponse getLatestForecast() {
        RainProbabilityResponse snapshot = latestSnapshot.get();
        if (snapshot == null) {
            throw new ForecastUnavailableException(
                    "Rain probability forecast is not available yet. Please try again shortly."
            );
        }
        return snapshot;
    }

    @Scheduled(fixedRateString = "${forecast.refresh-interval-ms:1800000}")
    public void refreshForecast() {
        try {
            log.info("Refreshing Valledupar rain probability forecast...");
            OpenMeteoForecastResponse rawForecast = openMeteoClient.fetchRecentHourlyForecast();
            List<HourlyForecastRow> rows = mapToRows(rawForecast.hourly());

            PredictResponse prediction = mlApiClient.predict(new PredictRequest(rows));
            RainProbabilityResponse snapshot = new RainProbabilityResponse(
                    prediction.rainProbabilityNext3h(),
                    prediction.referenceTime(),
                    OffsetDateTime.now(BOGOTA_ZONE).toString(),
                    prediction.rainThresholdMm(),
                    prediction.modelVersion(),
                    prediction.selectedModel()
            );

            latestSnapshot.set(snapshot);
            log.info("Forecast snapshot updated: probability={}, referenceTime={}",
                    snapshot.rainProbabilityNext3h(), snapshot.referenceTime());
        } catch (Exception ex) {
            if (latestSnapshot.get() != null) {
                log.warn("Forecast refresh failed; keeping last valid snapshot. Reason: {}", ex.getMessage());
            } else {
                log.error("Initial forecast refresh failed; no cached snapshot available yet. Reason: {}",
                        ex.getMessage());
            }
        }
    }

    private List<HourlyForecastRow> mapToRows(OpenMeteoForecastResponse.HourlyData hourly) {
        int size = hourly.time().size();
        if (size < MIN_REQUIRED_HOURS) {
            throw new ExternalApiException(
                    "Open-Meteo returned only " + size + " hourly rows; at least " + MIN_REQUIRED_HOURS + " are required."
            );
        }

        List<HourlyForecastRow> rows = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            rows.add(new HourlyForecastRow(
                    requireNonNull(hourly.time().get(i), "time", i),
                    requireNonNull(hourly.temperature2m().get(i), "temperature_2m", i),
                    requireNonNull(hourly.relativeHumidity2m().get(i), "relative_humidity_2m", i),
                    requireNonNull(hourly.dewPoint2m().get(i), "dew_point_2m", i),
                    requireNonNull(hourly.surfacePressure().get(i), "surface_pressure", i),
                    requireNonNull(hourly.cloudCover().get(i), "cloud_cover", i),
                    requireNonNull(hourly.cloudCoverLow().get(i), "cloud_cover_low", i),
                    requireNonNull(hourly.cloudCoverMid().get(i), "cloud_cover_mid", i),
                    requireNonNull(hourly.cloudCoverHigh().get(i), "cloud_cover_high", i),
                    requireNonNull(hourly.windSpeed10m().get(i), "wind_speed_10m", i),
                    requireNonNull(hourly.windDirection10m().get(i), "wind_direction_10m", i),
                    requireNonNull(hourly.windGusts10m().get(i), "wind_gusts_10m", i),
                    requireNonNull(hourly.precipitation().get(i), "precipitation", i)
            ));
        }
        return rows;
    }

    private <T> T requireNonNull(T value, String fieldName, int index) {
        if (value == null) {
            throw new ExternalApiException(
                    "Open-Meteo returned null for '" + fieldName + "' at index " + index
            );
        }
        return value;
    }
}