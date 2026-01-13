package com.terminal.monitor.repository;

import com.terminal.monitor.model.PackageInfo;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * PackageInfo Repository接口
 */
@Repository
public interface PackageInfoRepository extends JpaRepository<PackageInfo, Long> {
    
    List<PackageInfo> findByAgentId(String agentId);
}
