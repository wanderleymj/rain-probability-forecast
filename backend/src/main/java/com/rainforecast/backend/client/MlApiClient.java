package com.rainforecast.backend.client;

import com.rainforecast.backend.config.MlServiceProperties;
import com.rainforecast.backend.dto.HealthResponse;
import com.rainforecast.backend.dto.PredictRequest;
import com.rainforecast.backend.dto.PredictResponse;
import com.rainforecast.backend.exception.ExternalApiException;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;

import java.time.Duration;

@Component
public class MlApiClient {

    private final RestClient restClient;

    public MlApiClient(MlServiceProperties properties) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofMillis(properties.connectTimeoutMs()));
        factory.setReadTimeout(Duration.ofMillis(properties.readTimeoutMs()));

        this.restClient = RestClient.builder()
                .baseUrl(properties.baseUrl())
                .requestFactory(factory)
                .build();
    }

    public HealthResponse getHealth() {
        try {
            HealthResponse response = restClient.get()
                    .uri("/health")
                    .retrieve()
                    .body(HealthResponse.class);

            if (response == null) {
                throw new ExternalApiException("ML API /health returned an empty response");
            }
            return response;
        } catch (RestClientResponseException ex) {
            throw new ExternalApiException(
                    "ML API /health failed with status " + ex.getStatusCode().value() + ": " + ex.getResponseBodyAsString(),
                    ex
            );
        } catch (RestClientException ex) {
            throw new ExternalApiException("Failed to connect to ML API /health", ex);
        }
    }

    public PredictResponse predict(PredictRequest request) {
        try {
            PredictResponse response = restClient.post()
                    .uri("/predict")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(request)
                    .retrieve()
                    .body(PredictResponse.class);

            if (response == null) {
                throw new ExternalApiException("ML API /predict returned an empty response");
            }
            return response;
        } catch (RestClientResponseException ex) {
            String prefix = ex.getStatusCode().value() == 422
                    ? "ML API /predict rejected the request payload (422): "
                    : "ML API /predict failed with status " + ex.getStatusCode().value() + ": ";
            throw new ExternalApiException(prefix + ex.getResponseBodyAsString(), ex);
        } catch (RestClientException ex) {
            throw new ExternalApiException("Failed to connect to ML API /predict", ex);
        }
    }
}