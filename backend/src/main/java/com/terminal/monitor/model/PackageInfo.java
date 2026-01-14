package com.terminal.monitor.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 安装程序信息实体类
 */
@Data
@Entity
@Table(name = "packages")
public class PackageInfo {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String agentId;
    
    private String name;
    
    private String version;
    
    private String manager;
    
    private String architecture;
    
    private LocalDateTime collectTime;
}
