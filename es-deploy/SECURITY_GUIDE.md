# Elasticsearch 安全配置说明

## 🔐 安全认证信息

你的Elasticsearch现在已经启用了安全认证功能：

### 默认用户凭据：
- **用户名**: `elastic`
- **密码**: `elasticsearch123`
- **角色**: 超级管理员 (superuser)

## 🚀 启动服务

```bash
# 启动服务
docker compose up -d

# 查看启动日志
docker compose logs -f elasticsearch
```

## 🧪 验证访问

### 1. 使用curl测试（需要认证）

```bash
# 检查集群状态（需要用户名密码）
curl -u elastic:elasticsearch123 http://localhost:9200

# 查看集群健康状态
curl -u elastic:elasticsearch123 http://localhost:9200/_cluster/health

# 查看节点信息
curl -u elastic:elasticsearch123 http://localhost:9200/_nodes
```

### 2. 浏览器访问

访问 http://localhost:9200 时会提示输入用户名和密码：
- 用户名：`elastic`
- 密码：`elasticsearch123`

### 3. Kibana访问

- 访问地址：http://localhost:5601
- Kibana会自动使用配置的凭据连接Elasticsearch
- 在Kibana中登录时使用相同的用户名密码

## 📝 API使用示例

### 创建索引（需要认证）
```bash
curl -u elastic:elasticsearch123 -X PUT "localhost:9200/my-secure-index" -H 'Content-Type: application/json' -d'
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
        "analyzer": "ik_max_word"
      }
    }
  }
}'
```

### 添加文档（需要认证）
```bash
curl -u elastic:elasticsearch123 -X POST "localhost:9200/my-secure-index/_doc/1" -H 'Content-Type: application/json' -d'
{
  "title": "安全的Elasticsearch",
  "content": "这是一个启用了安全功能的Elasticsearch实例"
}'
```

### 搜索文档（需要认证）
```bash
curl -u elastic:elasticsearch123 -X GET "localhost:9200/my-secure-index/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": {
      "content": "安全"
    }
  }
}'
```

## 🔧 Python客户端示例

```python
from elasticsearch import Elasticsearch

# 创建带认证的客户端
es = Elasticsearch(
    ['http://localhost:9200'],
    http_auth=('elastic', 'elasticsearch123'),
    verify_certs=False
)

# 测试连接
info = es.info()
print(f"连接成功: {info['version']['number']}")

# 创建文档
doc = {
    'title': 'Python客户端测试',
    'content': '使用Python连接安全的Elasticsearch'
}

# 索引文档
response = es.index(index='python-test', doc_type='_doc', body=doc)
print(f"文档创建成功: {response['_id']}")

# 搜索文档
search_body = {
    'query': {
        'match': {
            'content': 'Python'
        }
    }
}

response = es.search(index='python-test', body=search_body)
print(f"搜索结果: {response['hits']['total']['value']} 条")
```

## 🛡️ 安全最佳实践

### 1. 修改默认密码
生产环境中应该修改默认密码：
```bash
# 修改elastic用户密码
curl -u elastic:elasticsearch123 -X POST "localhost:9200/_security/user/elastic/_password" -H 'Content-Type: application/json' -d'
{
  "password": "your_new_strong_password"
}'
```

### 2. 创建自定义用户
```bash
# 创建只读用户
curl -u elastic:elasticsearch123 -X POST "localhost:9200/_security/user/readonly_user" -H 'Content-Type: application/json' -d'
{
  "password": "readonly_password",
  "roles": ["viewer"],
  "full_name": "Read Only User"
}'
```

### 3. 创建自定义角色
```bash
# 创建自定义角色
curl -u elastic:elasticsearch123 -X POST "localhost:9200/_security/role/my_custom_role" -H 'Content-Type: application/json' -d'
{
  "cluster": ["monitor"],
  "indices": [
    {
      "names": ["my-index-*"],
      "privileges": ["read", "write"]
    }
  ]
}'
```

## ⚠️ 注意事项

1. **密码安全**: 生产环境请使用强密码
2. **网络安全**: 考虑使用HTTPS和证书
3. **角色控制**: 为不同用户分配合适的角色权限
4. **监控日志**: 定期检查安全日志
5. **备份恢复**: 确保安全配置的备份

## 🔍 故障排除

### 认证失败
```bash
# 检查用户是否存在
curl -u elastic:elasticsearch123 "localhost:9200/_security/user"

# 重置elastic用户密码（如果忘记）
docker exec -it elasticsearch /usr/share/elasticsearch/bin/elasticsearch-reset-password -u elastic
```

### Kibana连接问题
```bash
# 检查Kibana日志
docker compose logs kibana

# 确认Elasticsearch安全配置
curl -u elastic:elasticsearch123 "localhost:9200/_xpack/security"
```

## 📚 相关文档

- [Elasticsearch Security](https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-getting-started.html)
- [User Management](https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-users.html)
- [Role Management](https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-roles.html)
