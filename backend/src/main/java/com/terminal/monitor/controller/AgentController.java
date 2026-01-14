package com.terminal.monitor.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.terminal.monitor.model.*;
import com.terminal.monitor.repository.*;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/**
 * Agent管理控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/agents")
public class AgentController {
    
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
    
    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * Agent注册
     */
    @PostMapping("/register")
    public ResponseEntity<?> registerAgent(@RequestBody Map<String, Object> payload) {
        try {
            String agentId = (String) payload.get("agent_id");
            Map<String, Object> terminalInfo = (Map<String, Object>) payload.get("terminal_info");
            
            Agent agent = agentRepository.findByAgentId(agentId).orElse(new Agent());
            agent.setAgentId(agentId);
            agent.setHostname((String) terminalInfo.get("hostname"));
            agent.setIpAddress((String) terminalInfo.get("ip_address"));
            agent.setMacAddress((String) terminalInfo.get("mac_address"));
            agent.setOsType((String) terminalInfo.get("os_type"));
            agent.setOsVersion((String) terminalInfo.get("os_version"));
            agent.setRegisterTime(LocalDateTime.now());
            agent.setLastHeartbeat(LocalDateTime.now());
            agent.setStatus(Agent.AgentStatus.ONLINE);
            
            agentRepository.save(agent);
            
            log.info("Agent注册成功: {}", agentId);
            
            return ResponseEntity.ok(Map.of(
                "success", true,
                "message", "Agent注册成功",
                "agent_id", agentId
            ));
        } catch (Exception e) {
            log.error("Agent注册失败", e);
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "message", "Agent注册失败: " + e.getMessage()
            ));
        }
    }

    /**
     * Agent心跳
     */
    @PostMapping("/{agentId}/heartbeat")
    public ResponseEntity<?> heartbeat(@PathVariable String agentId) {
        try {
            Agent agent = agentRepository.findByAgentId(agentId).orElse(null);
            if (agent == null) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "message", "Agent不存在"
                ));
            }
            
            agent.setLastHeartbeat(LocalDateTime.now());
            agent.setStatus(Agent.AgentStatus.ONLINE);
            agentRepository.save(agent);
            
            return ResponseEntity.ok(Map.of("success", true));
        } catch (Exception e) {
            log.error("心跳处理失败", e);
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "message", "心跳处理失败"
            ));
        }
    }

    /**
     * 接收Agent上报的数据
     */
    @PostMapping("/{agentId}/data")
    public ResponseEntity<?> receiveData(@PathVariable String agentId,
                                        @RequestBody Map<String, Object> payload) {
        try {
            // 更新Agent心跳时间
            Agent agent = agentRepository.findByAgentId(agentId).orElse(null);
            if (agent != null) {
                agent.setLastHeartbeat(LocalDateTime.now());
                agentRepository.save(agent);
            }
            
            // 处理进程数据
            if (payload.containsKey("processes")) {
                List<Map<String, Object>> processes = (List<Map<String, Object>>) payload.get("processes");
                saveProcessData(agentId, processes);
            }
            
            // 处理端口数据
            if (payload.containsKey("ports")) {
                List<Map<String, Object>> ports = (List<Map<String, Object>>) payload.get("ports");
                savePortData(agentId, ports);
            }
            
            // 处理安装程序数据
            if (payload.containsKey("packages")) {
                List<Map<String, Object>> packages = (List<Map<String, Object>>) payload.get("packages");
                savePackageData(agentId, packages);
            }
            
            // 处理网络拓扑数据
            if (payload.containsKey("network_topology")) {
                Map<String, Object> topology = (Map<String, Object>) payload.get("network_topology");
                saveNetworkTopology(agentId, topology);
            }
            
            // 处理流量统计数据
            if (payload.containsKey("traffic_stats")) {
                Map<String, Object> stats = (Map<String, Object>) payload.get("traffic_stats");
                saveTrafficStats(agentId, stats);
            }
            
            // 处理安全基线检查结果
            if (payload.containsKey("security_baseline")) {
                List<Map<String, Object>> baseline = (List<Map<String, Object>>) payload.get("security_baseline");
                saveSecurityBaseline(agentId, baseline);
            }
            
            // 处理告警信息
            if (payload.containsKey("alerts")) {
                List<Map<String, Object>> alerts = (List<Map<String, Object>>) payload.get("alerts");
                saveAlerts(agentId, alerts);
            }
            
            log.info("数据接收成功: {}", agentId);
            
            return ResponseEntity.ok(Map.of(
                "success", true,
                "message", "数据接收成功"
            ));
        } catch (Exception e) {
            log.error("数据接收失败", e);
            return ResponseEntity.badRequest().body(Map.of(
                "success", false,
                "message", "数据接收失败: " + e.getMessage()
            ));
        }
    }

    /**
     * 保存进程数据
     */
    private void saveProcessData(String agentId, List<Map<String, Object>> processes) {
        // 删除旧数据
        List<ProcessInfo> oldProcesses = processInfoRepository.findByAgentIdAndCollectTimeBetween(
            agentId, LocalDateTime.now().minusDays(1), LocalDateTime.now()
        );
        processInfoRepository.deleteAll(oldProcesses);
        
        // 保存新数据
        for (Map<String, Object> proc : processes) {
            ProcessInfo processInfo = new ProcessInfo();
            processInfo.setAgentId(agentId);
            processInfo.setPid(((Number) proc.get("pid")).intValue());
            processInfo.setName((String) proc.get("name"));
            processInfo.setUsername((String) proc.get("username"));
            processInfo.setStatus((String) proc.get("status"));
            processInfo.setCpuPercent(((Number) proc.getOrDefault("cpu_percent", 0)).doubleValue());
            processInfo.setMemoryPercent(((Number) proc.getOrDefault("memory_percent", 0)).doubleValue());
            processInfo.setNumThreads(((Number) proc.getOrDefault("num_threads", 0)).intValue());
            processInfo.setConnections(((Number) proc.getOrDefault("connections", 0)).intValue());
            processInfo.setCmdline((String) proc.get("cmdline"));
            processInfo.setExe((String) proc.get("exe"));
            processInfo.setCollectTime(LocalDateTime.now());
            processInfoRepository.save(processInfo);
        }
    }

    /**
     * 保存端口数据
     */
    private void savePortData(String agentId, List<Map<String, Object>> ports) {
        // 删除旧数据
        List<PortInfo> oldPorts = portInfoRepository.findByAgentId(agentId);
        portInfoRepository.deleteAll(oldPorts);
        
        // 保存新数据
        for (Map<String, Object> port : ports) {
            PortInfo portInfo = new PortInfo();
            portInfo.setAgentId(agentId);
            portInfo.setLocalAddress((String) port.get("local_address"));
            portInfo.setLocalPort(((Number) port.get("local_port")).intValue());
            portInfo.setProtocol((String) port.get("protocol"));
            portInfo.setStatus((String) port.get("status"));
            portInfo.setPid(port.get("pid") != null ? ((Number) port.get("pid")).intValue() : null);
            portInfo.setProcessName((String) port.get("process_name"));
            portInfo.setCollectTime(LocalDateTime.now());
            portInfoRepository.save(portInfo);
        }
    }

    /**
     * 保存安装程序数据
     */
    private void savePackageData(String agentId, List<Map<String, Object>> packages) {
        // 删除旧数据
        List<PackageInfo> oldPackages = packageInfoRepository.findByAgentId(agentId);
        packageInfoRepository.deleteAll(oldPackages);
        
        // 保存新数据
        for (Map<String, Object> pkg : packages) {
            PackageInfo packageInfo = new PackageInfo();
            packageInfo.setAgentId(agentId);
            packageInfo.setName((String) pkg.get("name"));
            packageInfo.setVersion((String) pkg.get("version"));
            packageInfo.setManager((String) pkg.get("manager"));
            packageInfo.setArchitecture((String) pkg.get("architecture"));
            packageInfo.setCollectTime(LocalDateTime.now());
            packageInfoRepository.save(packageInfo);
        }
    }

    /**
     * 保存网络拓扑数据
     */
    private void saveNetworkTopology(String agentId, Map<String, Object> topology) {
        NetworkTopology networkTopology = new NetworkTopology();
        networkTopology.setAgentId(agentId);
        
        try {
            networkTopology.setNodes(objectMapper.writeValueAsString(topology.get("nodes")));
            networkTopology.setLinks(objectMapper.writeValueAsString(topology.get("links")));
            networkTopology.setNetworkStats(objectMapper.writeValueAsString(topology.get("network_stats")));
        } catch (Exception e) {
            log.error("保存网络拓扑数据失败", e);
            return;
        }
        
        networkTopology.setCollectTime(LocalDateTime.now());
        networkTopologyRepository.save(networkTopology);
    }

    /**
     * 保存流量统计数据
     */
    private void saveTrafficStats(String agentId, Map<String, Object> stats) {
        Map<String, Object> totalStats = (Map<String, Object>) stats.get("total");
        
        TrafficStats trafficStats = new TrafficStats();
        trafficStats.setAgentId(agentId);
        trafficStats.setInterfaceName("total");
        trafficStats.setBytesSent(((Number) totalStats.get("bytes_sent")).longValue());
        trafficStats.setBytesRecv(((Number) totalStats.get("bytes_recv")).longValue());
        trafficStats.setPacketsSent(((Number) totalStats.get("packets_sent")).longValue());
        trafficStats.setPacketsRecv(((Number) totalStats.get("packets_recv")).longValue());
        trafficStats.setCollectTime(LocalDateTime.now());
        trafficStatsRepository.save(trafficStats);
    }

    /**
     * 保存安全基线检查结果
     */
    private void saveSecurityBaseline(String agentId, List<Map<String, Object>> baseline) {
        for (Map<String, Object> check : baseline) {
            SecurityBaseline securityBaseline = new SecurityBaseline();
            securityBaseline.setAgentId(agentId);
            securityBaseline.setCheckType((String) check.get("check_type"));
            securityBaseline.setCheckName((String) check.get("check_name"));
            securityBaseline.setResult((String) check.get("result"));
            securityBaseline.setSeverity((String) check.get("severity"));
            securityBaseline.setDescription((String) check.get("description"));
            
            try {
                securityBaseline.setDetails(objectMapper.writeValueAsString(check.get("details")));
            } catch (Exception e) {
                log.error("保存安全基线详情失败", e);
            }
            
            securityBaseline.setCheckTime(LocalDateTime.now());
            securityBaselineRepository.save(securityBaseline);
        }
    }

    /**
     * 保存告警信息
     */
    private void saveAlerts(String agentId, List<Map<String, Object>> alerts) {
        for (Map<String, Object> alert : alerts) {
            Alert alertEntity = new Alert();
            alertEntity.setAgentId(agentId);
            alertEntity.setAlertType((String) alert.get("alert_type"));
            alertEntity.setSeverity((String) alert.get("severity"));
            alertEntity.setTitle((String) alert.get("title"));
            alertEntity.setDescription((String) alert.get("description"));
            
            try {
                alertEntity.setDetails(objectMapper.writeValueAsString(alert.get("details")));
            } catch (Exception e) {
                log.error("保存告警详情失败", e);
            }
            
            alertEntity.setStatus(Alert.AlertStatus.OPEN);
            alertEntity.setCreateTime(LocalDateTime.now());
            alertRepository.save(alertEntity);
        }
    }
}
