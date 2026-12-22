package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

@JsonIgnoreProperties(ignoreUnknown = true)
public record PredictResponse(
        @JsonProperty("rain_probability_next_3h") double rainProbabilityNext3h,
        @JsonProperty("rain_threshold_mm") double rainThresholdMm,
        @JsonProperty("model_version") String modelVersion,
        @JsonProperty("selected_model") String selectedModel,
        @JsonProperty("reference_time") String referenceTime
) {}