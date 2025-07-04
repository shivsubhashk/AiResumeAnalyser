package com.airesume.config;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;

@Configuration
public class KafkaConfig {
    
    @Bean
    public NewTopic resumeAnalysisRequestsTopic() {
        return TopicBuilder.name("resume-analysis-requests")
                .partitions(3)
                .replicas(1)
                .build();
    }
    
    @Bean
    public NewTopic resumeAnalysisResultsTopic() {
        return TopicBuilder.name("resume-analysis-results")
                .partitions(3)
                .replicas(1)
                .build();
    }
} 