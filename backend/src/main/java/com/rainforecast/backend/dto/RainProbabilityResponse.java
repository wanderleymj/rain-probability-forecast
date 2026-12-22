package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record RainProbabilityResponse(
        @JsonProperty("rain_probability_next_3h") double rainProbabilityNext3h,
        @JsonProperty("reference_time") String referenceTime,
        @JsonProperty("updated_at") String updatedAt,
        @JsonProperty("rain_threshold_mm") double rainThresholdMm,
        @JsonProperty("model_version") String modelVersion,
        @JsonProperty("selected_model") String selectedModel
) {}