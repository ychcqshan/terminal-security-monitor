package com.terminal.monitor;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 终端安全监控系统后台服务主程序
 */
@SpringBootApplication
public class SecurityMonitorApplication {

    public static void main(String[] args) {
        SpringApplication.run(SecurityMonitorApplication.class, args);
        System.out.println("========================================");
        System.out.println("终端安全监控系统后台服务已启动");
        System.out.println("访问地址: http://localhost:8080");
        System.out.println("========================================");
    }
}
