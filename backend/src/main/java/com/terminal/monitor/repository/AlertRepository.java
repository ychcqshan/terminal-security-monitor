package com.terminal.monitor.repository;

import com.terminal.monitor.model.Alert;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * Alert Repository接口
 */
@Repository
public interface AlertRepository extends JpaRepository<Alert, Long> {
    
    List<Alert> findByAgentId(String agentId);
    
    List<Alert> findByStatus(Alert.AlertStatus status);
    
    List<Alert> findBySeverity(String severity);
    
    List<Alert> findByAgentIdAndStatus(String agentId, Alert.AlertStatus status);
}
