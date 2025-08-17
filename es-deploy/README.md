# Elasticsearch 7.17.21 Docker 部署

这个项目使用Docker Compose来快速启动Elasticsearch 7.17.21和Kibana，适合新手学习使用。

## 环境要求

- Docker
- Docker Compose
- 至少2GB可用内存

## 启动服务

在deploy目录下执行以下命令：

```bash
# 启动所有服务（后台运行）
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f elasticsearch
docker-compose logs -f kibana
```

## 访问地址

- **Elasticsearch REST API**: http://localhost:9200
- **Kibana界面**: http://localhost:5601

## 验证安装

### 1. 检查Elasticsearch状态
```bash
curl http://localhost:9200
```

应该返回类似以下的JSON响应：
```json
{
  "name" : "node-1",
  "cluster_name" : "docker-cluster",
  "cluster_uuid" : "...",
  "version" : {
    "number" : "7.17.21",
    "build_flavor" : "default",
    "build_type" : "docker",
    "build_hash" : "...",
    "build_date" : "...",
    "build_snapshot" : false,
    "lucene_version" : "8.11.1",
    "minimum_wire_compatibility_version" : "6.8.0",
    "minimum_index_compatibility_version" : "6.0.0-beta1"
  },
  "tagline" : "You Know, for Search"
}
```

### 2. 检查集群健康状态
```bash
curl http://localhost:9200/_cluster/health
```

### 3. 创建第一个索引
```bash
curl -X PUT "localhost:9200/my-first-index" -H 'Content-Type: application/json' -d'
{
  "mappings": {
    "properties": {
      "title": {
        "type": "text"
      },
      "content": {
        "type": "text"
      }
    }
  }
}'
```

### 4. 添加文档
```bash
curl -X POST "localhost:9200/my-first-index/_doc/1" -H 'Content-Type: application/json' -d'
{
  "title": "我的第一个文档",
  "content": "这是Elasticsearch的第一个测试文档"
}'
```

### 5. 搜索文档
```bash
curl -X GET "localhost:9200/my-first-index/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": {
      "title": "文档"
    }
  }
}'
```

## 停止服务

```bash
# 停止所有服务
docker-compose down

# 停止服务并删除数据卷（注意：这会删除所有数据）
docker-compose down -v
```

## 配置说明

### Elasticsearch配置
- **版本**: 7.17.21
- **模式**: 单节点模式（适合开发和学习）
- **安全**: 已禁用（方便新手使用）
- **内存**: 512MB堆内存
- **端口**: 9200 (REST API), 9300 (节点通信)
- **数据持久化**: 使用Docker卷存储

### Kibana配置
- **版本**: 7.17.21
- **端口**: 5601
- **连接**: 自动连接到Elasticsearch

## 常见问题

### 1. 内存不足错误
如果遇到内存不足的错误，可以调整`ES_JAVA_OPTS`中的堆内存设置：
```yaml
- "ES_JAVA_OPTS=-Xms256m -Xmx256m"
```

### 2. 端口冲突
如果9200或5601端口被占用，可以修改docker-compose.yml中的端口映射：
```yaml
ports:
  - "9201:9200"  # 使用9201端口
```

### 3. 权限问题
在某些系统上可能需要设置文件权限：
```bash
sudo chown -R 1000:1000 elasticsearch_data
```

## 学习资源

- [Elasticsearch官方文档](https://www.elastic.co/guide/en/elasticsearch/reference/7.17/index.html)
- [Kibana官方文档](https://www.elastic.co/guide/en/kibana/7.17/index.html)
- [Elasticsearch中文文档](https://www.elastic.co/guide/cn/elasticsearch/guide/current/index.html)
