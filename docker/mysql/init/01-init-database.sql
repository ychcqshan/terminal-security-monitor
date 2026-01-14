-- 初始化数据库脚本
-- 该脚本在容器首次启动时执行

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS security_monitor CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE security_monitor;

-- 设置时区
SET GLOBAL time_zone = '+08:00';
