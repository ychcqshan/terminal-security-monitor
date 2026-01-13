package com.terminal.monitor.filter;

import com.terminal.monitor.config.SecurityConfig;
import jakarta.servlet.*;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.io.IOException;
import java.io.PrintWriter;

/**
 * Token认证过滤器
 */
@Slf4j
@Component
public class TokenAuthenticationFilter implements Filter {
    
    @Autowired
    private SecurityConfig securityConfig;
    
    private static final String TOKEN_HEADER = "Authorization";
    private static final String TOKEN_PREFIX = "Bearer ";
    
    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        HttpServletResponse httpResponse = (HttpServletResponse) response;
        
        // 如果没有启用Token验证，直接放行
        if (!securityConfig.isTokenValidationEnabled()) {
            chain.doFilter(request, response);
            return;
        }
        
        // 获取请求的Token
        String token = getTokenFromRequest(httpRequest);
        
        // 验证Token
        if (isValidToken(token)) {
            chain.doFilter(request, response);
        } else {
            log.warn("Token验证失败: uri={}, token={}", httpRequest.getRequestURI(), 
                     token != null ? "***" : "null");
            
            sendErrorResponse(httpResponse, HttpServletResponse.SC_UNAUTHORIZED,
                           "Authentication failed: invalid token or insufficient permissions");
        }
    }
    
    /**
     * 从请求中获取Token
     */
    private String getTokenFromRequest(HttpServletRequest request) {
        String bearerToken = request.getHeader(TOKEN_HEADER);
        
        // 检查是否Bearer Token
        if (StringUtils.hasText(bearerToken) && bearerToken.startsWith(TOKEN_PREFIX)) {
            return bearerToken.substring(TOKEN_PREFIX.length());
        }
        
        // 检查query参数中的token
        String queryToken = request.getParameter("token");
        if (StringUtils.hasText(queryToken)) {
            return queryToken;
        }
        
        return null;
    }
    
    /**
     * 验证Token是否有效
     */
    private boolean isValidToken(String token) {
        if (!StringUtils.hasText(token)) {
            return false;
        }
        
        return securityConfig.getAllowedTokens().contains(token);
    }
    
    /**
     * 发送错误响应
     */
    private void sendErrorResponse(HttpServletResponse response, int status, String message) 
            throws IOException {
        response.setStatus(status);
        response.setContentType("application/json;charset=UTF-8");
        
        PrintWriter writer = response.getWriter();
        writer.write("{\"code\":401,\"message\":\"" + message + "\",\"data\":null}");
        writer.flush();
    }
}
