# 终端安全监控系统 - Makefile

.PHONY: help build up down restart logs ps clean backup restore status

help:
	@echo "终端安全监控系统 - Docker 命令"
	@echo ""
	@echo "可用命令："
	@echo "  make build      - 构建所有镜像"
	@echo "  make up         - 启动所有服务"
	@echo "  make down       - 停止并删除所有容器"
	@echo "  make restart    - 重启所有服务"
	@echo "  make logs       - 查看所有服务日志"
	@echo "  make ps         - 查看服务状态"
	@echo "  make clean      - 清理所有容器、网络、卷"
	@echo "  make backup     - 备份数据库"
	@echo "  make restore    - 恢复数据库"
	@echo "  make status     - 检查服务健康状态"
	@echo "  make deploy     - 快速部署（使用脚本）"
	@echo ""

build:
	@echo "构建所有镜像..."
	docker-compose build --no-cache

up:
	@echo "启动所有服务..."
	docker-compose up -d

down:
	@echo "停止所有服务..."
	docker-compose stop

restart:
	@echo "重启所有服务..."
	docker-compose restart

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-mysql:
	docker-compose logs -f mysql

ps:
	docker-compose ps

clean:
	@echo "清理所有容器、网络、卷..."
	docker-compose down -v
	@echo "清理完成"

status:
	@echo "检查服务健康状态..."
	@echo ""
	@docker-compose ps
	@echo ""
	@echo "后端健康检查："
	@curl -sf http://localhost:8080/api/health && echo "  ✓ 后端正常" || echo "  ✗ 后端异常"
	@echo ""
	@echo "前端健康检查："
	@curl -sf http://localhost:80 && echo "  ✓ 前端正常" || echo "  ✗ 前端异常"
	@echo ""
	@echo "MySQL 健康检查："
	@docker-compose exec -T mysql mysqladmin ping -h localhost -u root -proot123456 --silent 2>/dev/null && echo "  ✓ MySQL 正常" || echo "  ✗ MySQL 异常"

backup:
	@echo "备份数据库..."
	@mkdir -p backups
	@docker-compose exec -T mysql mysqldump -u monitor_user -pmonitor_password security_monitor > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "备份完成: backups/backup_$(shell date +%Y%m%d_%H%M%S).sql"

restore:
	@echo "恢复数据库..."
	@read -p "请输入备份文件路径（如 backups/backup_20240101.sql）: " backup_file; \
	docker-compose exec -T mysql mysql -u monitor_user -pmonitor_password security_monitor < $$backup_file
	@echo "恢复完成"

deploy:
	@chmod +x docker-deploy.sh
	@./docker-deploy.sh

rebuild:
	@echo "重新构建并启动..."
	docker-compose up -d --build

enter-backend:
	docker-compose exec backend sh

enter-frontend:
	docker-compose exec frontend sh

enter-mysql:
	docker-compose exec mysql bash

connect-mysql:
	docker-compose exec mysql mysql -u monitor_user -pmonitor_password security_monitor
