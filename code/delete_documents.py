from elasticsearch import Elasticsearch
from lib.index_mappings import INDEX_MAPPINGS, INDEX_PREFIX_1

def delete_all_documents(es: Elasticsearch):
    """删除所有索引中的文档"""
    print("开始删除所有索引中的文档...")
    
    total_deleted = 0
    
    for category in INDEX_MAPPINGS.keys():
        index_name = f'{INDEX_PREFIX_1}_{category}'
        
        try:
            # 检查索引是否存在
            if not es.indices.exists(index=index_name):
                print(f"索引不存在: {index_name}")
                continue
            
            # 先查询当前文档数量
            count_result = es.count(index=index_name)
            doc_count = count_result['count']
            print(f"索引 {index_name} 当前有 {doc_count} 条文档")
            
            if doc_count == 0:
                print(f"索引 {index_name} 中没有文档需要删除")
                continue
            
            # 使用delete_by_query删除所有文档
            # match_all查询匹配所有文档 - ES8语法更新
            delete_result = es.delete_by_query(
                index=index_name,
                query={
                    "match_all": {}
                },
                wait_for_completion=True,  # 等待删除完成
                refresh=True  # 立即刷新索引
            )
            
            deleted_count = delete_result.get('deleted', 0)
            total_deleted += deleted_count
            
            print(f"成功删除索引 {index_name} 中的 {deleted_count} 条文档")
            
            # 验证删除结果
            verify_result = es.count(index=index_name)
            remaining_count = verify_result['count']
            if remaining_count == 0:
                print(f"验证成功: 索引 {index_name} 中已无文档")
            else:
                print(f"警告: 索引 {index_name} 中仍有 {remaining_count} 条文档")
                
        except Exception as e:
            print(f"删除索引 {index_name} 中的文档时发生错误: {e}")
    
    print(f"\n删除操作完成，总共删除了 {total_deleted} 条文档")

def delete_documents_by_category(es: Elasticsearch, category: str):
    """删除指定类别索引中的所有文档"""
    if category not in INDEX_MAPPINGS:
        print(f"错误: 不支持的类别 '{category}'")
        print(f"支持的类别: {list(INDEX_MAPPINGS.keys())}")
        return
    
    index_name = f'{INDEX_PREFIX_1}_{category}'
    
    try:
        # 检查索引是否存在
        if not es.indices.exists(index=index_name):
            print(f"索引不存在: {index_name}")
            return
        
        # 先查询当前文档数量
        count_result = es.count(index=index_name)
        doc_count = count_result['count']
        print(f"索引 {index_name} 当前有 {doc_count} 条文档")
        
        if doc_count == 0:
            print(f"索引 {index_name} 中没有文档需要删除")
            return
        
        # 删除所有文档 - ES8语法更新
        delete_result = es.delete_by_query(
            index=index_name,
            query={
                "match_all": {}
            },
            wait_for_completion=True,
            refresh=True
        )
        
        deleted_count = delete_result.get('deleted', 0)
        print(f"成功删除索引 {index_name} 中的 {deleted_count} 条文档")
        
        # 验证删除结果
        verify_result = es.count(index=index_name)
        remaining_count = verify_result['count']
        if remaining_count == 0:
            print(f"验证成功: 索引 {index_name} 中已无文档")
        else:
            print(f"警告: 索引 {index_name} 中仍有 {remaining_count} 条文档")
            
    except Exception as e:
        print(f"删除索引 {index_name} 中的文档时发生错误: {e}")

def show_document_counts(es: Elasticsearch):
    """显示所有索引的文档数量"""
    print("当前各索引文档数量:")
    total_docs = 0
    
    for category in INDEX_MAPPINGS.keys():
        index_name = f'{INDEX_PREFIX_1}_{category}'
        
        try:
            if es.indices.exists(index=index_name):
                count_result = es.count(index=index_name)
                doc_count = count_result['count']
                total_docs += doc_count
                print(f"  {index_name}: {doc_count} 条文档")
            else:
                print(f"  {index_name}: 索引不存在")
        except Exception as e:
            print(f"  {index_name}: 查询失败 - {e}")
    
    print(f"总计: {total_docs} 条文档")

def main():
    # 连接到Elasticsearch - ES8更新配置
    es = Elasticsearch(
        'http://localhost:9200', 
        basic_auth=("elastic", "elasticsearch123"),
        verify_certs=False,  # 开发环境禁用SSL验证
        ssl_show_warn=False  # 禁用SSL警告
    )
    
    # 测试连接
    try:
        if not es.ping():
            print("无法连接到Elasticsearch，请检查服务是否运行")
            return
        print("成功连接到Elasticsearch")
    except Exception as e:
        print(f"连接Elasticsearch失败: {e}")
        return
    
    # 显示删除前的文档数量
    print("\n删除前的文档统计:")
    show_document_counts(es)
    
    # 询问用户确认
    print(f"\n即将删除以下索引中的所有文档:")
    for category in INDEX_MAPPINGS.keys():
        index_name = f'{INDEX_PREFIX_1}_{category}'
        print(f"  - {index_name}")
    
    # 注释掉交互式确认，直接执行删除
    # confirm = input("\n确认删除所有文档？(y/N): ")
    # if confirm.lower() != 'y':
    #     print("操作已取消")
    #     return
    
    # 执行删除操作
    delete_all_documents(es)
    
    # 显示删除后的文档数量
    print("\n删除后的文档统计:")
    show_document_counts(es)

if __name__ == '__main__':
    main()
