from elasticsearch import Elasticsearch


def main():
    # 连接到本地的 Elasticsearch 实例
    es = Elasticsearch(
        "http://localhost:9200",
        basic_auth=("elastic", "elasticsearch123"),
        verify_certs=False,  # 开发环境禁用SSL验证
        ssl_show_warn=False  # 禁用SSL警告
    )

    query = {
        "query": {
            "bool": {
                "must": [],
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
        "min_score": 5.0,
        "aggs": {
            "by_country": {
                "terms": {
                    "field": "countryCode"
                },
                "aggs": {
                    "maxCityCode": {
                        "max": {
                            "field": "cityCode"
                        }
                    },  # 组内最大
                    "minCityCode": {
                        "min": {
                            "field": "cityCode"
                        }
                    }
                }
            }
        }
    }
    
    response = es.search(index="eslearn1_hotel", body=query)
    buckets = response['aggregations']['by_country']['buckets']
    print(buckets)


if __name__ == '__main__':
    main()
