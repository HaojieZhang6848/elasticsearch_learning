from elasticsearch import Elasticsearch

# 连接到本地的 Elasticsearch 实例
es = Elasticsearch(
    "http://localhost:9200",
    basic_auth=("elastic", "elasticsearch123"),
    verify_certs=False,  # 开发环境禁用SSL验证
    ssl_show_warn=False  # 禁用SSL警告
)

# 查询示例：在 "hotels" 索引中查找名称包含 "hotel" 的文档
query = {
    "query": {
        "bool": {
            "must": [
                {
                    "term": {
                        "countryCode": "CN"
                    }
                },
                {
                    "geo_distance": {
                        "distance": "300km",
                        "geoLocation": {
                            "lat": 31.22,
                            "lon": 121.48
                        }
                    }
                }
            ],
            "should": [
                {
                    "multi_match": {
                        "query": "tv wheelchair swimming gym luggage wifi parking store airport",
                        "fields": [
                            "description",
                            "hotelFacilities"
                        ]
                    }
                }
            ],
            "must_not": [
                {
                    "terms": {
                        "hotelRating": [
                            "OneStar",
                            "TwoStar"
                        ]
                    }
                }
            ]
        }
    },
    "size": "10",
    "min_score": 5.0
}

scroll = '2m'
response = es.search(index="eslearn1_hotel", body=query, scroll=scroll)
scroll_id = response['_scroll_id']
hits = response['hits']['hits']

while True:
    response = es.scroll(scroll_id=scroll_id, scroll=scroll)
    if not response['hits']['hits']:
        break
    hits.extend(response['hits']['hits'])

for hit in hits:
    print(hit["_source"])
print(len(hits), "documents found.")