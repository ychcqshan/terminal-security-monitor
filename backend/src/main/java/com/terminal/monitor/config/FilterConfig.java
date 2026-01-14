package com.terminal.monitor.config;

import com.terminal.monitor.filter.TokenAuthenticationFilter;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * 过滤器配置
 */
@Configuration
public class FilterConfig {
    
    @Autowired
    private TokenAuthenticationFilter tokenAuthenticationFilter;
    
    @Bean
    public FilterRegistrationBean<TokenAuthenticationFilter> tokenFilterRegistration() {
        FilterRegistrationBean<TokenAuthenticationFilter> registration = new FilterRegistrationBean<>();
        registration.setFilter(tokenAuthenticationFilter);
        registration.addUrlPatterns("/api/*");
        registration.setName("tokenAuthenticationFilter");
        registration.setOrder(1);
        return registration;
    }
}
