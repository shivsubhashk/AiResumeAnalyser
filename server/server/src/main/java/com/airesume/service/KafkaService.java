package com.airesume.service;

import com.airesume.model.ResumeAnalysisRequest;
import com.airesume.controller.RewriteController;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Service;
import java.util.UUID;
import java.util.Map;

@Service
public class KafkaService {
    
    @Autowired
    private KafkaTemplate<String, String> kafkaTemplate;
    
    @Autowired
    private ObjectMapper objectMapper;
    
    @Autowired
    private RewriteController rewriteController;
    
    private static final String RESUME_ANALYSIS_TOPIC = "resume-analysis-requests";
    private static final String RESUME_RESULTS_TOPIC = "resume-analysis-results";
    
    public String publishResumeAnalysisRequest(String userId, String resumeText, String jobDescription, ResumeAnalysisRequest.RequestType requestType) {
        try {
            String requestId = UUID.randomUUID().toString();
            ResumeAnalysisRequest request = new ResumeAnalysisRequest(requestId, userId, resumeText, jobDescription, requestType);
            
            String message = objectMapper.writeValueAsString(request);
            kafkaTemplate.send(RESUME_ANALYSIS_TOPIC, requestId, message);
            
            return requestId;
        } catch (Exception e) {
            throw new RuntimeException("Failed to publish analysis request", e);
        }
    }
    
    @KafkaListener(topics = RESUME_RESULTS_TOPIC, groupId = "resume-backend")
    public void handleAnalysisResults(String message) {
        try {
            // Handle results from AI service
            System.out.println("Received analysis result: " + message);
            // Parse message
            ObjectMapper mapper = new ObjectMapper();
            Map<String, Object> resultMap = mapper.readValue(message, Map.class);
            String requestId = (String) resultMap.get("requestId");
            String status = (String) resultMap.get("status");
            Object result = resultMap.get("result");
            // If this is a rewrite result, update the controller
            if (resultMap.containsKey("result") && status != null && status.equals("completed")) {
                rewriteController.updateRewriteResult(requestId, result);
            }
            // TODO: handle other request types
        } catch (Exception e) {
            System.err.println("Error processing analysis result: " + e.getMessage());
        }
    }
} 