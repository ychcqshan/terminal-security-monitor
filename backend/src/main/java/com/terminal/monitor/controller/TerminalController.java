package com.terminal.monitor.controller;

import com.terminal.monitor.common.ApiResponse;
import com.terminal.monitor.model.*;
import com.terminal.monitor.repository.*;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * 终端管理和监控控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/terminals")
public class TerminalController {
    
    @Autowired
    private AgentRepository agentRepository;
    
    @Autowired
    private ProcessInfoRepository processInfoRepository;
    
    @Autowired
    private PortInfoRepository portInfoRepository;
    
    @Autowired
    private PackageInfoRepository packageInfoRepository;
    
    @Autowired
    private SecurityBaselineRepository securityBaselineRepository;
    
    @Autowired
    private AlertRepository alertRepository;
    
    @Autowired
    private NetworkTopologyRepository networkTopologyRepository;
    
    @Autowired
    private TrafficStatsRepository trafficStatsRepository;

    /**
     * 获取所有终端列表
     */
    @GetMapping
    public ApiResponse<List<Agent>> getAllTerminals() {
        return ApiResponse.success(agentRepository.findAll());
    }

    /**
     * 获取在线终端列表
     */
    @GetMapping("/online")
    public ApiResponse<List<Agent>> getOnlineTerminals() {
        return ApiResponse.success(agentRepository.findByStatus(Agent.AgentStatus.ONLINE));
    }

    /**
     * 根据ID获取终端详情
     */
    @GetMapping("/{agentId}")
    public ApiResponse<Agent> getTerminal(@PathVariable String agentId) {
        Optional<Agent> agent = agentRepository.findByAgentId(agentId);
        return agent.map(ApiResponse::success)
                   .orElseGet(() -> ApiResponse.error("终端不存在"));
    }

    /**
     * 获取终端进程信息
     */
    @GetMapping("/{agentId}/processes")
    public ApiResponse<List<ProcessInfo>> getProcesses(@PathVariable String agentId) {
        List<ProcessInfo> processes = processInfoRepository.findLatestByAgentId(agentId);
        return ApiResponse.success(processes);
    }

    /**
     * 获取终端端口信息
     */
    @GetMapping("/{agentId}/ports")
    public ApiResponse<List<PortInfo>> getPorts(@PathVariable String agentId) {
        List<PortInfo> ports = portInfoRepository.findByAgentId(agentId);
        return ApiResponse.success(ports);
    }

    /**
     * 获取终端安装程序信息
     */
    @GetMapping("/{agentId}/packages")
    public ApiResponse<List<PackageInfo>> getPackages(@PathVariable String agentId) {
        List<PackageInfo> packages = packageInfoRepository.findByAgentId(agentId);
        return ApiResponse.success(packages);
    }

    /**
     * 获取网络拓扑
     */
    @GetMapping("/{agentId}/network-topology")
    public ApiResponse<NetworkTopology> getNetworkTopology(@PathVariable String agentId) {
        Optional<NetworkTopology> topology = networkTopologyRepository.findLatestByAgentId(agentId);
        return topology.map(ApiResponse::success)
                        .orElseGet(() -> ApiResponse.error("未找到网络拓扑数据"));
    }

    /**
     * 获取流量统计
     */
    @GetMapping("/{agentId}/traffic-stats")
    public ApiResponse<List<TrafficStats>> getTrafficStats(@PathVariable String agentId) {
        List<TrafficStats> stats = trafficStatsRepository.findByAgentIdOrderByCollectTimeDesc(agentId);
        return ApiResponse.success(stats);
    }

    /**
     * 获取安全基线检查结果
     */
    @GetMapping("/{agentId}/security-baseline")
    public ApiResponse<List<SecurityBaseline>> getSecurityBaseline(@PathVariable String agentId) {
        List<SecurityBaseline> baseline = securityBaselineRepository.findLatestByAgentId(agentId);
        return ApiResponse.success(baseline);
    }

    /**
     * 获取告警列表
     */
    @GetMapping("/{agentId}/alerts")
    public ApiResponse<List<Alert>> getAlerts(@PathVariable String agentId) {
        List<Alert> alerts = alertRepository.findByAgentId(agentId);
        return ApiResponse.success(alerts);
    }

    /**
     * 获取所有告警
     */
    @GetMapping("/alerts/all")
    public ApiResponse<List<Alert>> getAllAlerts() {
        return ApiResponse.success(alertRepository.findAll());
    }

    /**
     * 获取未解决的告警
     */
    @GetMapping("/alerts/open")
    public ApiResponse<List<Alert>> getOpenAlerts() {
        return ApiResponse.success(alertRepository.findByStatus(Alert.AlertStatus.OPEN));
    }

    /**
     * 解决告警
     */
    @PutMapping("/alerts/{alertId}/resolve")
    public ApiResponse<Alert> resolveAlert(@PathVariable Long alertId,
                                           @RequestBody Map<String, String> request) {
        Optional<Alert> alertOpt = alertRepository.findById(alertId);
        if (alertOpt.isPresent()) {
            Alert alert = alertOpt.get();
            alert.setStatus(Alert.AlertStatus.RESOLVED);
            alert.setResolveNote(request.get("note"));
            alertRepository.save(alert);
            return ApiResponse.success(alert);
        }
        return ApiResponse.error("告警不存在");
    }

    /**
     * 获取终端统计信息
     */
    @GetMapping("/statistics")
    public ApiResponse<Map<String, Object>> getStatistics() {
        Map<String, Object> stats = new HashMap<>();
        stats.put("total", agentRepository.count());
        stats.put("online", agentRepository.findByStatus(Agent.AgentStatus.ONLINE).size());
        stats.put("offline", agentRepository.findByStatus(Agent.AgentStatus.OFFLINE).size());
        stats.put("openAlerts", alertRepository.findByStatus(Alert.AlertStatus.OPEN).size());
        return ApiResponse.success(stats);
    }
}
