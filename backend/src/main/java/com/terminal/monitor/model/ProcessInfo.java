package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 进程信息实体类
 */
@Data
@Entity
@Table(name = "processes")
public class ProcessInfo {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private Integer pid;
    
    private String name;
    
    private String username;
    
    private String status;
    
    private Double cpuPercent;
    
    private Double memoryPercent;
    
    private LocalDateTime createTime;
    
    private Integer numThreads;
    
    private Integer connections;
    
    @Column(columnDefinition = "TEXT")
    private String cmdline;
    
    @Column(columnDefinition = "TEXT")
    private String exe;
    
    private LocalDateTime collectTime;
    
    // 索引
    @Column(name = "agent_id", insertable = false, updatable = false)
    private String agentIdIndex;
}
