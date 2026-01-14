package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 告警实体类
 */
@Data
@Entity
@Table(name = "alerts")
public class Alert {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private String alertType;
    
    private String severity;
    
    private String title;
    
    @Column(columnDefinition = "TEXT")
    private String description;
    
    @Column(columnDefinition = "JSON")
    private String details;
    
    @Enumerated(EnumType.STRING)
    private AlertStatus status = AlertStatus.OPEN;
    
    private LocalDateTime createTime;
    
    private LocalDateTime resolveTime;
    
    private String resolveNote;
    
    @Column(columnDefinition = "TEXT")
    private String assignedTo;

    public enum AlertStatus {
        OPEN, IN_PROGRESS, RESOLVED, CLOSED
    }
}
