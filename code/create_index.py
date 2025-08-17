from elasticsearch import Elasticsearch
from lib.index_mappings import INDEX_MAPPINGS, INDEX_PREFIX_1

def create_indices(es: Elasticsearch):
    for category, mappings in INDEX_MAPPINGS.items():
        index_name = f'{INDEX_PREFIX_1}_{category}'
        if not es.indices.exists(index=index_name):
            # ES8: 使用关键字参数而不是body参数
            es.indices.create(index=index_name, **mappings)
            print(f"已创建索引: {index_name}")
        else:
            print(f"索引已存在: {index_name}")

def delete_indices(es: Elasticsearch):
    for category, mappings in INDEX_MAPPINGS.items():
        index_name = f'{INDEX_PREFIX_1}_{category}'
        if es.indices.exists(index=index_name):
            es.indices.delete(index=index_name)
            print(f"已删除索引: {index_name}")
        else:
            print(f"索引不存在: {index_name}")

def main():
    # ES8: 更新连接配置，确保与ES8兼容
    es = Elasticsearch(
        'http://localhost:9200', 
        basic_auth=("elastic", "elasticsearch123"),
        verify_certs=False,  # 开发环境禁用SSL验证
        ssl_show_warn=False  # 禁用SSL警告
    )
    delete_indices(es)
    create_indices(es)


if __name__ == '__main__':
    main()
