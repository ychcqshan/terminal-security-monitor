package com.terminal.monitor.repository;

import com.terminal.monitor.model.NetworkTopology;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.Optional;

/**
 * NetworkTopology Repository接口
 */
@Repository
public interface NetworkTopologyRepository extends JpaRepository<NetworkTopology, Long> {
    
    @Query("SELECT nt FROM NetworkTopology nt WHERE nt.agentId = :agentId ORDER BY nt.collectTime DESC")
    Optional<NetworkTopology> findLatestByAgentId(String agentId);
}
