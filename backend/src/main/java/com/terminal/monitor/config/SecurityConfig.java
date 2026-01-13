package com.terminal.monitor.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

/**
 * 安全配置
 */
@Configuration
public class SecurityConfig {
    
    @Value("${auth.tokens:}")
    private String authTokens;
    
    /**
     * 获取允许的Token列表
     */
    public Set<String> getAllowedTokens() {
        if (authTokens == null || authTokens.trim().isEmpty()) {
            // 如果没有配置Token，返回空集合，表示不进行验证
            return new HashSet<>();
        }
        return new HashSet<>(Arrays.asList(authTokens.split(",")));
    }
    
    /**
     * 是否启用Token验证
     */
    public boolean isTokenValidationEnabled() {
        return authTokens != null && !authTokens.trim().isEmpty();
    }
}
