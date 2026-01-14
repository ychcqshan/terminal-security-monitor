package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 流量统计实体类
 */
@Data
@Entity
@Table(name = "traffic_stats")
public class TrafficStats {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private String interfaceName;
    
    private Long bytesSent;
    
    private Long bytesRecv;
    
    private Long packetsSent;
    
    private Long packetsRecv;
    
    private Integer errorIn;
    
    private Integer errorOut;
    
    private LocalDateTime collectTime;
}
