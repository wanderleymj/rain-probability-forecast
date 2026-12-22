package com.rainforecast.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

@JsonIgnoreProperties(ignoreUnknown = true)
public record HealthResponse(
        String status,
        @JsonProperty("model_version") String modelVersion,
        @JsonProperty("selected_model") String selectedModel,
        @JsonProperty("feature_count") int featureCount
) {}