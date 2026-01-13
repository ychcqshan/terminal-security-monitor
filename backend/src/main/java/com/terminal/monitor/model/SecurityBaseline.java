package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 安全基线检查结果实体类
 */
@Data
@Entity
@Table(name = "security_baseline")
public class SecurityBaseline {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private String checkType;
    
    private String checkName;
    
    private String result;
    
    private String severity;
    
    @Column(columnDefinition = "TEXT")
    private String description;
    
    @Column(columnDefinition = "JSON")
    private String details;
    
    private LocalDateTime checkTime;
}
