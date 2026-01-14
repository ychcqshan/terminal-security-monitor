package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 端口信息实体类
 */
@Data
@Entity
@Table(name = "ports")
public class PortInfo {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private String localAddress;
    
    private Integer localPort;
    
    private String protocol;
    
    private String status;
    
    private Integer pid;
    
    private String processName;
    
    private LocalDateTime collectTime;
}
