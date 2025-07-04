package com.airesume.service;

import com.airesume.model.User;
import com.airesume.repository.UserRepository;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Service;
import java.security.Key;
import java.time.LocalDateTime;
import java.util.Date;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

@Service
public class AuthService {
    
    @Autowired
    private UserRepository userRepository;
    
    private final BCryptPasswordEncoder passwordEncoder = new BCryptPasswordEncoder();
    private final Key jwtSecret = Keys.secretKeyFor(SignatureAlgorithm.HS256);
    private final long jwtExpiration = 86400000; // 24 hours
    
    public Map<String, Object> registerUser(String email, String password, User.UserPlan plan) {
        Map<String, Object> response = new HashMap<>();
        
        try {
            if (userRepository.existsByEmail(email)) {
                response.put("success", false);
                response.put("error", "Email already registered");
                return response;
            }
            
            String passwordHash = passwordEncoder.encode(password);
            User user = new User(email, passwordHash);
            user.setPlan(plan);
            
            User savedUser = userRepository.save(user);
            String token = generateToken(savedUser);
            
            response.put("success", true);
            response.put("user", createUserResponse(savedUser));
            response.put("token", token);
            response.put("message", "User registered successfully with " + plan.toString().toLowerCase() + " plan");
            
        } catch (Exception e) {
            response.put("success", false);
            response.put("error", "Registration failed: " + e.getMessage());
        }
        
        return response;
    }
    
    public Map<String, Object> loginUser(String email, String password) {
        Map<String, Object> response = new HashMap<>();
        
        try {
            Optional<User> userOpt = userRepository.findByEmail(email);
            if (userOpt.isEmpty()) {
                response.put("success", false);
                response.put("error", "Invalid credentials");
                return response;
            }
            
            User user = userOpt.get();
            if (!passwordEncoder.matches(password, user.getPasswordHash())) {
                response.put("success", false);
                response.put("error", "Invalid credentials");
                return response;
            }
            
            if (!user.getIsActive()) {
                response.put("success", false);
                response.put("error", "Account is deactivated");
                return response;
            }
            
            // Update last login
            user.setLastLogin(LocalDateTime.now());
            userRepository.save(user);
            
            String token = generateToken(user);
            
            response.put("success", true);
            response.put("user", createUserResponse(user));
            response.put("token", token);
            response.put("message", "Login successful");
            
        } catch (Exception e) {
            response.put("success", false);
            response.put("error", "Login failed: " + e.getMessage());
        }
        
        return response;
    }
    
    public Optional<User> validateToken(String token) {
        try {
            Claims claims = Jwts.parserBuilder()
                .setSigningKey(jwtSecret)
                .build()
                .parseClaimsJws(token)
                .getBody();
            
            String userId = claims.getSubject();
            return userRepository.findById(userId);
            
        } catch (Exception e) {
            return Optional.empty();
        }
    }
    
    private String generateToken(User user) {
        Date now = new Date();
        Date expiryDate = new Date(now.getTime() + jwtExpiration);
        
        return Jwts.builder()
            .setSubject(user.getId())
            .setIssuedAt(now)
            .setExpiration(expiryDate)
            .signWith(jwtSecret)
            .compact();
    }
    
    private Map<String, Object> createUserResponse(User user) {
        Map<String, Object> userResponse = new HashMap<>();
        userResponse.put("id", user.getId());
        userResponse.put("email", user.getEmail());
        userResponse.put("plan", user.getPlan().toString().toLowerCase());
        userResponse.put("created_at", user.getCreatedAt().toString());
        userResponse.put("last_login", user.getLastLogin().toString());
        userResponse.put("usage_count", user.getUsageCount());
        userResponse.put("max_requests_per_month", user.getMaxRequestsPerMonth());
        userResponse.put("is_active", user.getIsActive());
        return userResponse;
    }
} 