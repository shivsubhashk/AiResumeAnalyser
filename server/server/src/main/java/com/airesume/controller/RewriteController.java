package com.airesume.controller;

import com.airesume.model.ResumeAnalysisRequest;
import com.airesume.model.ResumeAnalysisRequest.RequestType;
import com.airesume.service.KafkaService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@RestController
@RequestMapping("/api/rewrite")
@CrossOrigin(origins = "*")
public class RewriteController {
    @Autowired
    private KafkaService kafkaService;

    // In-memory store for demo (replace with DB in production)
    private final Map<String, RewriteStatus> rewriteStatusMap = new ConcurrentHashMap<>();

    @PostMapping
    public ResponseEntity<Map<String, Object>> requestRewrite(@RequestBody RewriteRequest request) {
        // In production, get userId from JWT
        String userId = request.getUserId() != null ? request.getUserId() : "demo-user";
        String requestId = kafkaService.publishResumeAnalysisRequest(
                userId,
                request.getResumeText(),
                request.getJobDescription(),
                RequestType.RESUME_REWRITE
        );
        rewriteStatusMap.put(requestId, new RewriteStatus("pending", null));
        return ResponseEntity.ok(Map.of("success", true, "requestId", requestId, "status", "pending"));
    }

    @GetMapping("/status/{requestId}")
    public ResponseEntity<Map<String, Object>> getRewriteStatus(@PathVariable String requestId) {
        RewriteStatus status = rewriteStatusMap.get(requestId);
        if (status == null) {
            return ResponseEntity.ok(Map.of("success", false, "error", "Request not found"));
        }
        return ResponseEntity.ok(Map.of("success", true, "status", status.getStatus(), "result", status.getResult()));
    }

    // This method should be called by the Kafka consumer in KafkaService when a result arrives
    public void updateRewriteResult(String requestId, Object result) {
        rewriteStatusMap.put(requestId, new RewriteStatus("completed", result));
    }

    // DTOs
    public static class RewriteRequest {
        private String resumeText;
        private String jobDescription;
        private String userId;
        public String getResumeText() { return resumeText; }
        public void setResumeText(String resumeText) { this.resumeText = resumeText; }
        public String getJobDescription() { return jobDescription; }
        public void setJobDescription(String jobDescription) { this.jobDescription = jobDescription; }
        public String getUserId() { return userId; }
        public void setUserId(String userId) { this.userId = userId; }
    }
    public static class RewriteStatus {
        private String status;
        private Object result;
        public RewriteStatus(String status, Object result) {
            this.status = status;
            this.result = result;
        }
        public String getStatus() { return status; }
        public Object getResult() { return result; }
    }
} 