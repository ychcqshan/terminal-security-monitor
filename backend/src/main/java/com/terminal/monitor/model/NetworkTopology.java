package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 网络拓扑实体类
 */
@Data
@Entity
@Table(name = "network_topology")
public class NetworkTopology {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    @Column(columnDefinition = "JSON")
    private String nodes;
    
    @Column(columnDefinition = "JSON")
    private String links;
    
    @Column(columnDefinition = "JSON")
    private String networkStats;
    
    private LocalDateTime collectTime;
}
