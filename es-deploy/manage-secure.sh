#!/bin/bash

# Elasticsearch Docker管理脚本 (安全版本)

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Elasticsearch认证信息
ES_USER="elastic"
ES_PASS="elasticsearch123"
ES_URL="http://localhost:9200"
KIBANA_USER="kibana_system"
KIBANA_PASS="kibana123"

# 打印彩色消息
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Docker是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker未安装，请先安装Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose未安装，请先安装Docker Compose"
        exit 1
    fi
}

# 下载和安装IK分析器插件
install_ik_plugin() {
    local plugin_dir="./plugins/analysis-ik"
    local plugin_zip="elasticsearch-analysis-ik-8.17.9.zip"
    local download_url="https://release.infinilabs.com/analysis-ik/stable/elasticsearch-analysis-ik-8.17.9.zip"
    
    # 检查插件目录是否已存在
    if [ -d "$plugin_dir" ]; then
        print_message "IK分析器插件目录已存在，跳过安装"
        return 0
    fi
    
    print_message "准备安装IK分析器插件..."
    
    # 检查zip文件是否已存在
    if [ ! -f "$plugin_zip" ]; then
        print_message "下载IK分析器插件: $download_url"
        if command -v wget &> /dev/null; then
            wget -O "$plugin_zip" "$download_url"
        elif command -v curl &> /dev/null; then
            curl -L -o "$plugin_zip" "$download_url"
        else
            print_error "未找到wget或curl命令，无法下载插件"
            exit 1
        fi
        
        # 检查下载是否成功
        if [ ! -f "$plugin_zip" ]; then
            print_error "插件下载失败"
            exit 1
        fi
        print_message "✅ 插件下载完成"
    else
        print_message "插件文件已存在，跳过下载"
    fi
    
    # 创建插件目录
    print_message "创建插件目录并解压..."
    mkdir -p "$plugin_dir"
    
    # 解压插件到指定目录
    if command -v unzip &> /dev/null; then
        unzip -q "$plugin_zip" -d "$plugin_dir"
        print_message "✅ IK分析器插件安装完成"
    else
        print_error "未找到unzip命令，无法解压插件"
        exit 1
    fi
}

# 设置Kibana系统用户密码
setup_kibana_password() {
    print_message "设置Kibana系统用户密码..."
    
    # 等待Elasticsearch启动
    local max_attempts=30
    local attempt=1
    while [ $attempt -le $max_attempts ]; do
        if curl -u "$ES_USER:$ES_PASS" -s "$ES_URL" > /dev/null 2>&1; then
            print_message "Elasticsearch已启动，开始设置Kibana密码"
            break
        fi
        print_message "等待Elasticsearch启动... ($attempt/$max_attempts)"
        sleep 10
        ((attempt++))
    done
    
    if [ $attempt -gt $max_attempts ]; then
        print_error "Elasticsearch启动超时"
        return 1
    fi
    
    # 设置kibana_system用户密码
    print_message "设置kibana_system用户密码..."
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/_security/user/kibana_system/_password" \
        -H 'Content-Type: application/json' \
        -d"{\"password\":\"$KIBANA_PASS\"}" \
        > /dev/null 2>&1
    
    if [ $? -eq 0 ]; then
        print_message "✅ Kibana系统用户密码设置成功"
    else
        print_error "❌ Kibana系统用户密码设置失败"
        return 1
    fi
}

# 启动服务
start_services() {
    # 首先安装IK分析器插件
    install_ik_plugin
    
    print_message "启动Elasticsearch服务..."
    # 先只启动Elasticsearch
    docker compose up -d elasticsearch
    
    # 设置Kibana系统用户密码
    setup_kibana_password
    
    print_message "启动Kibana服务..."
    # 设置环境变量并启动Kibana
    export KIBANA_PASSWORD="$KIBANA_PASS"
    docker compose up -d kibana
    
    print_message "等待所有服务启动..."
    sleep 15
    
    print_message "检查服务状态..."
    docker compose ps
    
    print_message "服务访问地址："
    echo "  - Elasticsearch: $ES_URL (用户名: $ES_USER, 密码: $ES_PASS)"
    echo "  - Kibana: http://localhost:5601 (使用Elasticsearch用户名密码登录)"
}

# 停止服务
stop_services() {
    print_message "停止服务..."
    docker compose down
}

# 重启服务
restart_services() {
    print_message "重启服务..."
    docker compose restart
}

# 查看日志
view_logs() {
    if [ "$1" == "elasticsearch" ]; then
        docker compose logs -f elasticsearch
    elif [ "$1" == "kibana" ]; then
        docker compose logs -f kibana
    else
        docker compose logs -f
    fi
}

# 检查服务状态
check_status() {
    print_message "检查Elasticsearch状态..."
    if curl -u "$ES_USER:$ES_PASS" -s "$ES_URL" > /dev/null; then
        print_message "✅ Elasticsearch运行正常"
        echo "集群信息："
        curl -u "$ES_USER:$ES_PASS" -s "$ES_URL" | jq .
    else
        print_error "❌ Elasticsearch无法访问"
        return 1
    fi
    
    print_message "检查Kibana状态..."
    if curl -s http://localhost:5601 > /dev/null; then
        print_message "✅ Kibana运行正常"
    else
        print_error "❌ Kibana无法访问"
    fi
    
    print_message "检查集群健康状态..."
    curl -u "$ES_USER:$ES_PASS" -s "$ES_URL/_cluster/health" | jq .
}

# 测试IK分词器
test_ik() {
    print_message "测试IK分词器功能..."
    
    print_message "1. 测试ik_smart分词器："
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/_analyze" -H 'Content-Type: application/json' -d'
    {
      "analyzer": "ik_smart",
      "text": "我是中国人，我爱我的祖国"
    }' 2>/dev/null | jq -r '.tokens[] | .token'
    
    echo ""
    print_message "2. 测试ik_max_word分词器："
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/_analyze" -H 'Content-Type: application/json' -d'
    {
      "analyzer": "ik_max_word", 
      "text": "我是中国人，我爱我的祖国"
    }' 2>/dev/null | jq -r '.tokens[] | .token'
    
    echo ""
    print_message "3. 对比标准分词器："
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/_analyze" -H 'Content-Type: application/json' -d'
    {
      "analyzer": "standard",
      "text": "我是中国人，我爱我的祖国"
    }' 2>/dev/null | jq -r '.tokens[] | .token'
}

# 创建测试索引和数据
create_test_data() {
    print_message "创建测试索引和数据..."
    
    # 创建索引
    print_message "1. 创建中文文章索引..."
    curl -u "$ES_USER:$ES_PASS" -X PUT "$ES_URL/chinese_articles" -H 'Content-Type: application/json' -d'
    {
      "mappings": {
        "properties": {
          "title": {
            "type": "text",
            "analyzer": "ik_max_word",
            "search_analyzer": "ik_smart"
          },
          "content": {
            "type": "text",
            "analyzer": "ik_max_word",
            "search_analyzer": "ik_smart"
          },
          "summary": {
            "type": "text",
            "analyzer": "ik_smart"
          },
          "tags": {
            "type": "keyword"
          },
          "publish_date": {
            "type": "date"
          }
        }
      }
    }' 2>/dev/null | jq .
    
    # 添加测试文档
    print_message "2. 添加测试文档..."
    
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/chinese_articles/_doc/1" -H 'Content-Type: application/json' -d'
    {
      "title": "人工智能技术发展趋势",
      "content": "人工智能是计算机科学的一个分支，它企图了解智能的实质，并生产出一种新的能以人类智能相似的方式做出反应的智能机器。",
      "summary": "探讨人工智能技术的最新发展趋势和应用前景",
      "tags": ["人工智能", "技术", "科学"],
      "publish_date": "2024-01-15"
    }' 2>/dev/null | jq .
    
    curl -u "$ES_USER:$ES_PASS" -X POST "$ES_URL/chinese_articles/_doc/2" -H 'Content-Type: application/json' -d'
    {
      "title": "机器学习算法详解",
      "content": "机器学习是人工智能的一个重要分支，通过算法使计算机系统能够自动从数据中学习并改进性能。",
      "summary": "详细介绍各种机器学习算法的原理和应用",
      "tags": ["机器学习", "算法", "数据"],
      "publish_date": "2024-01-20"
    }' 2>/dev/null | jq .
    
    print_message "✅ 测试数据创建完成！"
}

# 测试搜索功能
test_search() {
    print_message "测试中文搜索功能..."
    
    print_message "1. 搜索包含'人工智能'的文档："
    curl -u "$ES_USER:$ES_PASS" -X GET "$ES_URL/chinese_articles/_search" -H 'Content-Type: application/json' -d'
    {
      "query": {
        "match": {
          "content": "人工智能"
        }
      }
    }' 2>/dev/null | jq '.hits.hits[] | {title: ._source.title, score: ._score}'
    
    echo ""
    print_message "2. 多字段搜索'机器学习'："
    curl -u "$ES_USER:$ES_PASS" -X GET "$ES_URL/chinese_articles/_search" -H 'Content-Type: application/json' -d'
    {
      "query": {
        "multi_match": {
          "query": "机器学习",
          "fields": ["title", "content", "summary"]
        }
      }
    }' 2>/dev/null | jq '.hits.hits[] | {title: ._source.title, score: ._score}'
}

# 显示认证信息
show_auth() {
    print_message "Elasticsearch认证信息："
    echo "  URL: $ES_URL"
    echo "  用户名: $ES_USER"
    echo "  密码: $ES_PASS"
    echo ""
    print_message "测试连接："
    echo "  curl -u $ES_USER:$ES_PASS $ES_URL"
}

# 清理数据
clean_data() {
    read -p "确定要删除所有数据吗？(y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_warning "删除所有数据和容器..."
        docker compose down -v
        docker system prune -f
        print_message "清理完成"
    else
        print_message "取消清理操作"
    fi
}

# 显示帮助信息
show_help() {
    echo "Elasticsearch Docker管理脚本 (安全版本)"
    echo ""
    echo "用法: $0 [命令]"
    echo ""
    echo "可用命令:"
    echo "  start        启动服务"
    echo "  stop         停止服务"
    echo "  restart      重启服务"
    echo "  status       检查服务状态"
    echo "  auth         显示认证信息"
    echo "  test-ik      测试IK分词器功能"
    echo "  create-data  创建测试索引和数据"
    echo "  test-search  测试中文搜索功能"
    echo "  logs         查看所有日志"
    echo "  logs-es      查看Elasticsearch日志"
    echo "  logs-kb      查看Kibana日志"
    echo "  clean        清理所有数据（危险操作）"
    echo "  help         显示此帮助信息"
    echo ""
}

# 主函数
main() {
    check_docker
    
    case "${1:-help}" in
        "start")
            start_services
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            restart_services
            ;;
        "status")
            check_status
            ;;
        "auth")
            show_auth
            ;;
        "test-ik")
            test_ik
            ;;
        "create-data")
            create_test_data
            ;;
        "test-search")
            test_search
            ;;
        "logs")
            view_logs
            ;;
        "logs-es")
            view_logs "elasticsearch"
            ;;
        "logs-kb")
            view_logs "kibana"
            ;;
        "clean")
            clean_data
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

main "$@"
