#!/bin/bash

# 终端安全监控系统 - Docker 快速部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 函数：打印信息
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 函数：检查命令是否存在
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 函数：检查依赖
check_dependencies() {
    print_info "检查依赖..."

    if ! command_exists docker; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi

    if ! command_exists docker-compose; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi

    print_info "依赖检查通过"
}

# 函数：检查环境变量文件
check_env_file() {
    if [ ! -f .env ]; then
        print_warn ".env 文件不存在，从 .env.example 复制..."
        cp .env.example .env
        print_warn "请编辑 .env 文件，配置必要的环境变量"
        read -p "按 Enter 继续（请确保已配置 .env 文件）..."
    fi
}

# 函数：停止现有服务
stop_existing_services() {
    print_info "停止现有服务..."
    docker-compose down 2>/dev/null || true
}

# 函数：构建镜像
build_images() {
    print_info "构建 Docker 镜像..."
    docker-compose build --no-cache
}

# 函数：启动服务
start_services() {
    print_info "启动服务..."
    docker-compose up -d
}

# 函数：等待服务就绪
wait_for_services() {
    print_info "等待服务就绪..."

    # 等待 MySQL
    print_info "等待 MySQL 就绪..."
    timeout=60
    while ! docker-compose exec -T mysql mysqladmin ping -h localhost -u root -p${MYSQL_ROOT_PASSWORD:-root123456} --silent 2>/dev/null; do
        timeout=$((timeout - 1))
        if [ $timeout -le 0 ]; then
            print_error "MySQL 启动超时"
            exit 1
        fi
        sleep 1
    done
    print_info "MySQL 已就绪"

    # 等待后端
    print_info "等待后端服务就绪..."
    timeout=120
    while ! curl -sf http://localhost:8080/api/health >/dev/null 2>&1; do
        timeout=$((timeout - 1))
        if [ $timeout -le 0 ]; then
            print_error "后端服务启动超时"
            exit 1
        fi
        sleep 1
    done
    print_info "后端服务已就绪"

    # 等待前端
    print_info "等待前端服务就绪..."
    timeout=60
    while ! curl -sf http://localhost:80 >/dev/null 2>&1; do
        timeout=$((timeout - 1))
        if [ $timeout -le 0 ]; then
            print_error "前端服务启动超时"
            exit 1
        fi
        sleep 1
    done
    print_info "前端服务已就绪"
}

# 函数：显示服务状态
show_status() {
    print_info "服务状态："
    docker-compose ps
}

# 函数：显示访问信息
show_access_info() {
    echo ""
    echo "========================================="
    print_info "部署完成！"
    echo "========================================="
    echo ""
    echo "服务访问地址："
    echo "  前端界面: http://localhost"
    echo "  后端API:  http://localhost:8080/api"
    echo "  H2控制台: http://localhost:8080/h2-console"
    echo ""
    echo "常用命令："
    echo "  查看日志: docker-compose logs -f"
    echo "  停止服务: docker-compose stop"
    echo "  重启服务: docker-compose restart"
    echo "  删除服务: docker-compose down -v"
    echo ""
    echo "========================================="
}

# 主函数
main() {
    echo ""
    echo "========================================="
    print_info "终端安全监控系统 - Docker 部署"
    echo "========================================="
    echo ""

    # 检查依赖
    check_dependencies

    # 检查环境变量文件
    check_env_file

    # 停止现有服务
    stop_existing_services

    # 构建镜像
    build_images

    # 启动服务
    start_services

    # 等待服务就绪
    wait_for_services

    # 显示服务状态
    show_status

    # 显示访问信息
    show_access_info
}

# 执行主函数
main
