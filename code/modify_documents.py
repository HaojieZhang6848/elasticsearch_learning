from elasticsearch import Elasticsearch


def main():
    # 连接到本地的 Elasticsearch 实例
    es = Elasticsearch(
        "http://localhost:9200",
        basic_auth=("elastic", "elasticsearch123"),
        verify_certs=False,  # 开发环境禁用SSL验证
        ssl_show_warn=False  # 禁用SSL警告
    )

    index_name = "eslearn1_hotel"
    doc_id = "1360997_Hotel Riviera dei Fiori"
    new_doc = {
        "doc": {
            "hotelName": 'Hotel Riviera dei Fiori 花卷的酒店'
        }
    }

    response = es.update(index=index_name, id=doc_id, body=new_doc)
    print(response)

if __name__ == '__main__':
    main()
