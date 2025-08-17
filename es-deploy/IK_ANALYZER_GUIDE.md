# IK分词器使用指南

## 🔍 什么是IK分词器？

IK分词器是专门为中文设计的Elasticsearch分词插件，能够智能地将中文文本按词语进行分割，而不是按字符分割。

## 📦 安装验证

启动服务后，验证IK分词器是否安装成功：

```bash
# 检查已安装的插件
curl "http://localhost:9200/_cat/plugins?v"
```

应该看到类似输出：
```
name   component version type url
node-1 analysis-ik 7.17.21 j
```

## 🧪 分词测试

### 1. 测试ik_max_word分词器

```bash
curl -X POST "localhost:9200/_analyze" -H 'Content-Type: application/json' -d'
{
  "analyzer": "ik_max_word",
  "text": "我是中国人，我爱我的祖国"
}'
```

### 2. 测试ik_smart分词器

```bash
curl -X POST "localhost:9200/_analyze" -H 'Content-Type: application/json' -d'
{
  "analyzer": "ik_smart",
  "text": "我是中国人，我爱我的祖国"
}'
```

### 3. 对比默认分词器

```bash
curl -X POST "localhost:9200/_analyze" -H 'Content-Type: application/json' -d'
{
  "analyzer": "standard",
  "text": "我是中国人，我爱我的祖国"
}'
```

## 📋 创建使用IK分词器的索引

### 1. 创建包含中文字段的索引

```bash
curl -X PUT "localhost:9200/chinese_articles" -H 'Content-Type: application/json' -d'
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
  },
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0
  }
}'
```

### 2. 添加中文文档

```bash
curl -X POST "localhost:9200/chinese_articles/_doc/1" -H 'Content-Type: application/json' -d'
{
  "title": "人工智能技术发展趋势",
  "content": "人工智能是计算机科学的一个分支，它企图了解智能的实质，并生产出一种新的能以人类智能相似的方式做出反应的智能机器。",
  "summary": "探讨人工智能技术的最新发展趋势和应用前景",
  "tags": ["人工智能", "技术", "科学"],
  "publish_date": "2024-01-15"
}'

curl -X POST "localhost:9200/chinese_articles/_doc/2" -H 'Content-Type: application/json' -d'
{
  "title": "机器学习算法详解",
  "content": "机器学习是人工智能的一个重要分支，通过算法使计算机系统能够自动从数据中学习并改进性能。",
  "summary": "详细介绍各种机器学习算法的原理和应用",
  "tags": ["机器学习", "算法", "数据"],
  "publish_date": "2024-01-20"
}'

curl -X POST "localhost:9200/chinese_articles/_doc/3" -H 'Content-Type: application/json' -d'
{
  "title": "深度学习神经网络",
  "content": "深度学习是机器学习的一个子集，基于人工神经网络的表示学习方法，能够模拟人脑的工作方式。",
  "summary": "介绍深度学习和神经网络的基本概念",
  "tags": ["深度学习", "神经网络", "人工智能"],
  "publish_date": "2024-01-25"
}'
```

## 🔍 中文搜索示例

### 1. 基本中文搜索

```bash
curl -X GET "localhost:9200/chinese_articles/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": {
      "content": "人工智能"
    }
  }
}'
```

### 2. 多字段搜索

```bash
curl -X GET "localhost:9200/chinese_articles/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "multi_match": {
      "query": "机器学习",
      "fields": ["title", "content", "summary"]
    }
  }
}'
```

### 3. 短语搜索

```bash
curl -X GET "localhost:9200/chinese_articles/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match_phrase": {
      "content": "计算机科学"
    }
  }
}'
```

### 4. 布尔查询

```bash
curl -X GET "localhost:9200/chinese_articles/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "bool": {
      "must": [
        {"match": {"content": "学习"}}
      ],
      "should": [
        {"match": {"title": "算法"}},
        {"match": {"title": "智能"}}
      ],
      "filter": [
        {"range": {"publish_date": {"gte": "2024-01-01"}}}
      ]
    }
  }
}'
```

## 🎯 分词器选择建议

### 索引时（Index Time）：
- **ik_max_word**：提供更多的分词可能性，提高搜索召回率
- 适合需要高召回率的场景

### 搜索时（Search Time）：
- **ik_smart**：减少不必要的匹配，提高搜索精确度
- 适合提供更精确的搜索结果

### 配置示例：
```json
{
  "title": {
    "type": "text",
    "analyzer": "ik_max_word",      // 索引时使用最大化分词
    "search_analyzer": "ik_smart"   // 搜索时使用智能分词
  }
}
```

## 🔧 自定义词典

如果需要添加自定义词汇，可以通过以下方式：

### 1. 创建自定义词典文件

```bash
# 在容器中添加自定义词典
docker exec -it elasticsearch bash
echo "程序员" >> /usr/share/elasticsearch/plugins/ik/config/custom.dic
echo "人工智能" >> /usr/share/elasticsearch/plugins/ik/config/custom.dic
```

### 2. 修改IK配置文件

```bash
# 编辑IK配置文件
docker exec -it elasticsearch vi /usr/share/elasticsearch/plugins/ik/config/IKAnalyzer.cfg.xml
```

添加自定义词典：
```xml
<properties>
    <comment>IK Analyzer 扩展配置</comment>
    <entry key="ext_dict">custom.dic</entry>
</properties>
```

### 3. 重启Elasticsearch

```bash
docker-compose restart elasticsearch
```

## 📊 性能对比

| 分词器 | 中文文本 | 分词结果 | 适用场景 |
|--------|----------|----------|----------|
| standard | "北京大学" | ["北", "京", "大", "学"] | 英文文档 |
| ik_smart | "北京大学" | ["北京大学"] | 精确搜索 |
| ik_max_word | "北京大学" | ["北京大学", "北京", "大学"] | 模糊搜索 |

## 🚀 最佳实践

1. **索引设计**：对中文字段使用IK分词器
2. **分词器选择**：索引用max_word，搜索用smart
3. **性能优化**：根据业务需求选择合适的分词粒度
4. **词典维护**：定期更新自定义词典
5. **测试验证**：使用_analyze API测试分词效果
