package com.terminal.monitor.repository;

import com.terminal.monitor.model.Agent;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Agent Repository接口
 */
@Repository
public interface AgentRepository extends JpaRepository<Agent, Long> {
    
    /**
     * 根据agentId查询
     */
    Optional<Agent> findByAgentId(String agentId);
    
    /**
     * 根据状态查询
     */
    List<Agent> findByStatus(Agent.AgentStatus status);
    
    /**
     * 根据分组查询
     */
    List<Agent> findByGroup(String group);
    
    /**
     * 查询最后心跳时间超过指定时间的Agent
     */
    List<Agent> findByLastHeartbeatBefore(LocalDateTime time);
}
