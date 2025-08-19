import json
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from lib.index_mappings import INDEX_PREFIX_1
import pandas as pd

def read_ndjson_file(file_path):
    """读取NDJSON文件并返回文档列表"""
    documents = []
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line_number, line in enumerate(file, 1):
                line = line.strip()
                if line:
                    try:
                        doc = json.loads(line)
                        documents.append(doc)
                    except json.JSONDecodeError as e:
                        print(f"第{line_number}行JSON解析错误: {e}")
                        continue
        print(f"成功读取 {len(documents)} 条文档")
        return documents
    except FileNotFoundError:
        print(f"文件不存在: {file_path}")
        return []
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return []


def prepare_bulk_data(documents):
    """根据文档类别准备批量插入数据"""
    bulk_data = []
    category_counts = {}

    for doc in documents:
        category = doc.get('category')
        if not category:
            print("跳过没有category字段的文档")
            continue

        # 统计每个类别的文档数量
        category_counts[category] = category_counts.get(category, 0) + 1

        # 构建索引名称
        index_name = f"{INDEX_PREFIX_1}_{category}"

        # 准备bulk操作的数据结构
        bulk_action = {
            "_index": index_name,
            "_source": doc
        }
        bulk_data.append(bulk_action)

    print("文档分类统计:")
    for category, count in category_counts.items():
        print(f"  {category}: {count} 条文档")

    return bulk_data


def insert_documents(es, bulk_data):
    """批量插入文档到Elasticsearch"""
    if not bulk_data:
        print("没有数据需要插入")
        return

    try:
        # 使用bulk helper进行批量插入
        success_count, failed_items = bulk(
            es,
            bulk_data,
            chunk_size=100,  # 每批处理100条文档
            request_timeout=60  # 超时时间60秒
        )

        print(f"成功插入 {success_count} 条文档")

        if failed_items:
            print(f"插入失败 {len(failed_items)} 条文档")
            for item in failed_items[:5]:  # 只显示前5个失败的详情
                print(f"失败详情: {item}")

    except Exception as e:
        print(f"批量插入时发生错误: {e}")


def check_indices_exist(es, categories):
    """检查所需的索引是否存在"""
    missing_indices = []
    for category in categories:
        index_name = f"{INDEX_PREFIX_1}_{category}"
        if not es.indices.exists(index=index_name):
            missing_indices.append(index_name)

    if missing_indices:
        print("以下索引不存在，请先运行create_index.py创建索引:")
        for index in missing_indices:
            print(f"  - {index}")
        return False
    return True


def verify_insertion(es, categories):
    """验证插入结果"""
    print("\n插入结果验证:")
    total_docs = 0
    for category in categories:
        index_name = f"{INDEX_PREFIX_1}_{category}"
        try:
            result = es.count(index=index_name)
            count = result['count']
            total_docs += count
            print(f"  {index_name}: {count} 条文档")
        except Exception as e:
            print(f"  {index_name}: 查询失败 - {e}")

    print(f"总计: {total_docs} 条文档")


def put_movie_news_poetry_product(es):
    """处理电影、新闻、诗歌、产品等文档的批量插入"""
    # 读取数据文件
    data_file = "data/sample_data.ndjson"
    print(f"读取数据文件: {data_file}")
    documents = read_ndjson_file(data_file)

    if not documents:
        print("没有读取到任何文档")
        return

    # 获取文档中的所有类别
    categories = set(doc.get('category') for doc in documents if doc.get('category'))
    print(f"发现的文档类别: {list(categories)}")

    # 检查索引是否存在
    if not check_indices_exist(es, categories):
        return

    # 准备批量插入数据
    print("\n准备批量插入数据...")
    bulk_data = prepare_bulk_data(documents)

    # 执行批量插入
    print("\n开始批量插入文档...")
    insert_documents(es, bulk_data)

    # 验证插入结果
    verify_insertion(es, categories)


def put_hotels(es):
    hotels = pd.read_csv('data/sample_hotels.csv')
    hotels = hotels.fillna('')  # 替换NaN为''
    hotel_docs = []
    print(f"成功读取 {len(hotels)} 条酒店文档")

    def is_legal_geo_location(lon, lat):
        return -180 <= lon <= 180 and -90 <= lat <= 90

    for idx in range(len(hotels)):
        hotel = hotels.iloc[idx]
        try:
            geo_location = {
                'lat': float(hotel[' Map'].split('|')[0]),
                'lon': float(hotel[' Map'].split('|')[1])
            }
            if not is_legal_geo_location(geo_location['lon'], geo_location['lat']):
                print(f"酒店 {hotel[' HotelName']} 的地理位置 {hotel[' Map']} 不合法，使用默认值")
                geo_location = {
                    'lat': 0.0,
                    'lon': 0.0
                }
        except Exception as e:
            print(f"解析酒店 {hotel[' HotelName']} 的地理位置 {hotel[' Map']} 时发生错误: {e}, 使用默认值")
            geo_location = {
                'lat': 0.0,
                'lon': 0.0
            }
        hotel_doc = {
            'countryCode': hotel['countyCode'],
            'countryName': hotel[' countyName'],
            'cityCode': hotel[' cityCode'],
            'hotelCode': hotel[' HotelCode'],
            'hotelName': hotel[' HotelName'],
            'hotelRating': hotel[' HotelRating'],
            'address': hotel[' Address'],
            'attractions': hotel[' Attractions'],
            'description': hotel[' Description'],
            'faxNumber': hotel[' FaxNumber'],
            'hotelFacilities': hotel[' HotelFacilities'],
            'geoLocation': geo_location,
            'phoneNumber': hotel[' PhoneNumber'],
            'pinCode': hotel[' PinCode'],
            'hotelWebsiteUrl': hotel[' HotelWebsiteUrl']
        }
        hotel_docs.append(hotel_doc)

    bulk_data = []
    for hotel in hotel_docs:
        action = {
            "_index": f"{INDEX_PREFIX_1}_hotel",
            "_id": str(hotel['hotelCode']) + "_" + hotel['hotelName'],
            "_source": hotel
        }
        bulk_data.append(action)
    # 检查酒店索引是否存在
    hotel_index = f"{INDEX_PREFIX_1}_hotel"
    if not es.indices.exists(index=hotel_index):
        print(f"索引 {hotel_index} 不存在，请先运行create_index.py创建索引")
        return

    try:
        success_count, failed_items = bulk(
            es,
            bulk_data,
            chunk_size=100,  # 每批处理100条文档
            request_timeout=60,  # 超时时间60秒
        )
        print(f"成功插入 {success_count} 条酒店文档")
        if failed_items:
            print(f"插入失败 {len(failed_items)} 条酒店文档")
    except Exception as e:
        print(f"批量插入酒店文档时发生错误: {e}")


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

    # 调用新提取的函数处理文档插入
    put_movie_news_poetry_product(es)

    print("=======处理酒店数据=======")
    # 处理酒店文档插入
    put_hotels(es)


if __name__ == '__main__':
    main()
