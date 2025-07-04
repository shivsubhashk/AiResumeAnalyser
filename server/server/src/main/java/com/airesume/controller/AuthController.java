package com.airesume.controller;

import com.airesume.model.User;
import com.airesume.service.AuthService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Map;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "*")
public class AuthController {
    
    @Autowired
    private AuthService authService;
    
    @PostMapping("/register")
    public ResponseEntity<Map<String, Object>> register(@RequestBody RegisterRequest request) {
        User.UserPlan plan = "paid".equalsIgnoreCase(request.getPlan()) ? User.UserPlan.PAID : User.UserPlan.FREE;
        Map<String, Object> result = authService.registerUser(request.getEmail(), request.getPassword(), plan);
        return ResponseEntity.ok(result);
    }
    
    @PostMapping("/login")
    public ResponseEntity<Map<String, Object>> login(@RequestBody LoginRequest request) {
        Map<String, Object> result = authService.loginUser(request.getEmail(), request.getPassword());
        return ResponseEntity.ok(result);
    }
    
    @GetMapping("/verify")
    public ResponseEntity<Map<String, Object>> verifyToken(@RequestHeader("Authorization") String authHeader) {
        if (authHeader == null || !authHeader.startsWith("Bearer ")) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", "Invalid token"));
        }
        
        String token = authHeader.substring(7);
        java.util.Optional<User> userOpt = authService.validateToken(token);
        
        if (userOpt.isPresent()) {
            User user = userOpt.get();
            Map<String, Object> userResponse = Map.of(
                "success", true,
                "user", Map.of(
                    "id", user.getId(),
                    "email", user.getEmail(),
                    "plan", user.getPlan().toString().toLowerCase(),
                    "usage_count", user.getUsageCount(),
                    "max_requests_per_month", user.getMaxRequestsPerMonth(),
                    "last_login", user.getLastLogin().toString()
                )
            );
            return ResponseEntity.ok(userResponse);
        } else {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", "Invalid token"));
        }
    }
    
    // Request DTOs
    public static class RegisterRequest {
        private String email;
        private String password;
        private String plan = "free";
        
        // Getters and Setters
        public String getEmail() { return email; }
        public void setEmail(String email) { this.email = email; }
        
        public String getPassword() { return password; }
        public void setPassword(String password) { this.password = password; }
        
        public String getPlan() { return plan; }
        public void setPlan(String plan) { this.plan = plan; }
    }
    
    public static class LoginRequest {
        private String email;
        private String password;
        
        // Getters and Setters
        public String getEmail() { return email; }
        public void setEmail(String email) { this.email = email; }
        
        public String getPassword() { return password; }
        public void setPassword(String password) { this.password = password; }
    }
} 