package com.terminal.monitor.repository;

import com.terminal.monitor.model.SecurityBaseline;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

/**
 * SecurityBaseline Repository接口
 */
@Repository
public interface SecurityBaselineRepository extends JpaRepository<SecurityBaseline, Long> {
    
    List<SecurityBaseline> findByAgentId(String agentId);
    
    @Query("SELECT sb FROM SecurityBaseline sb WHERE sb.agentId = :agentId ORDER BY sb.checkTime DESC")
    List<SecurityBaseline> findLatestByAgentId(String agentId);
    
    List<SecurityBaseline> findByAgentIdAndCheckTimeBetween(
        String agentId, LocalDateTime startTime, LocalDateTime endTime
    );
}
