package com.rainforecast.backend.controller;

import com.rainforecast.backend.dto.RainProbabilityResponse;
import com.rainforecast.backend.service.RainForecastService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/forecast")
public class ForecastController {

    private final RainForecastService rainForecastService;

    public ForecastController(RainForecastService rainForecastService) {
        this.rainForecastService = rainForecastService;
    }

    @GetMapping("/rain-probability")
    public RainProbabilityResponse getRainProbability() {
        return rainForecastService.getLatestForecast();
    }
}