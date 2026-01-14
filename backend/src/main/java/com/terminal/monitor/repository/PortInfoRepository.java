package com.terminal.monitor.repository;

import com.terminal.monitor.model.PortInfo;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * PortInfo Repository接口
 */
@Repository
public interface PortInfoRepository extends JpaRepository<PortInfo, Long> {
    
    List<PortInfo> findByAgentId(String agentId);
}
