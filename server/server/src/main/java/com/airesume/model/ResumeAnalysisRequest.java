package com.airesume.model;

import java.time.LocalDateTime;

public class ResumeAnalysisRequest {
    private String requestId;
    private String userId;
    private String resumeText;
    private String jobDescription;
    private RequestType requestType;
    private LocalDateTime createdAt;
    private RequestStatus status;
    
    public enum RequestType {
        ATS_ANALYSIS,
        RESUME_REWRITE,
        FEEDBACK_GENERATION,
        PDF_GENERATION
    }
    
    public enum RequestStatus {
        PENDING,
        PROCESSING,
        COMPLETED,
        FAILED
    }
    
    // Constructors
    public ResumeAnalysisRequest() {}
    
    public ResumeAnalysisRequest(String requestId, String userId, String resumeText, String jobDescription, RequestType requestType) {
        this.requestId = requestId;
        this.userId = userId;
        this.resumeText = resumeText;
        this.jobDescription = jobDescription;
        this.requestType = requestType;
        this.createdAt = LocalDateTime.now();
        this.status = RequestStatus.PENDING;
    }
    
    // Getters and Setters
    public String getRequestId() { return requestId; }
    public void setRequestId(String requestId) { this.requestId = requestId; }
    
    public String getUserId() { return userId; }
    public void setUserId(String userId) { this.userId = userId; }
    
    public String getResumeText() { return resumeText; }
    public void setResumeText(String resumeText) { this.resumeText = resumeText; }
    
    public String getJobDescription() { return jobDescription; }
    public void setJobDescription(String jobDescription) { this.jobDescription = jobDescription; }
    
    public RequestType getRequestType() { return requestType; }
    public void setRequestType(RequestType requestType) { this.requestType = requestType; }
    
    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }
    
    public RequestStatus getStatus() { return status; }
    public void setStatus(RequestStatus status) { this.status = status; }
} 