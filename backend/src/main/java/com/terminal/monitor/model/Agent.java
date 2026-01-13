package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * Agent实体类
 */
@Data
@Entity
@Table(name = "agents")
public class Agent {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(unique = true, nullable = false)
    private String agentId;
    
    private String hostname;
    
    private String ipAddress;
    
    private String macAddress;
    
    private String osType;
    
    private String osVersion;
    
    @Column(updatable = false)
    private LocalDateTime registerTime;
    
    private LocalDateTime lastHeartbeat;
    
    @Enumerated(EnumType.STRING)
    private AgentStatus status = AgentStatus.ONLINE;
    
    private String group;
    
    @Column(columnDefinition = "TEXT")
    private String description;

    public enum AgentStatus {
        ONLINE, OFFLINE, DISABLED
    }
}
