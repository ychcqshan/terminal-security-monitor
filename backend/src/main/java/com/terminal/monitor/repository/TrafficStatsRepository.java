package com.terminal.monitor.repository;

import com.terminal.monitor.model.TrafficStats;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * TrafficStats Repository接口
 */
@Repository
public interface TrafficStatsRepository extends JpaRepository<TrafficStats, Long> {
    
    List<TrafficStats> findByAgentId(String agentId);
    
    List<TrafficStats> findByAgentIdOrderByCollectTimeDesc(String agentId);
}
