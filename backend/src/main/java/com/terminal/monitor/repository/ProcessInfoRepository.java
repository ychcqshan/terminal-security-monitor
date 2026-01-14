package com.terminal.monitor.repository;

import com.terminal.monitor.model.ProcessInfo;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

/**
 * ProcessInfo Repository接口
 */
@Repository
public interface ProcessInfoRepository extends JpaRepository<ProcessInfo, Long> {
    
    /**
     * 根据agentId查询最新的进程信息
     */
    @Query("SELECT p FROM ProcessInfo p WHERE p.agentId = :agentId ORDER BY p.collectTime DESC")
    List<ProcessInfo> findLatestByAgentId(String agentId);
    
    /**
     * 根据agentId和时间范围查询
     */
    List<ProcessInfo> findByAgentIdAndCollectTimeBetween(
        String agentId, LocalDateTime startTime, LocalDateTime endTime
    );
}
