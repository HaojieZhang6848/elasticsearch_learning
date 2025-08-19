INDEX_MAPPINGS = {
    'news': {
        'mappings': {
            'properties': {
                'category': {'type': 'keyword'},
                'city': {'type': 'keyword'},
                'content': {'type': 'text', 'analyzer': 'ik_smart'},
                'created_at': {'type': 'date'},
                'lang': {'type': 'keyword'},
                'news_category': {'type': 'keyword'},
                'published_at': {'type': 'date'},
                'source': {'type': 'keyword'},
                'tags': {'type': 'keyword'},
                'title': {'type': 'text', 'analyzer': 'ik_smart'}
            }
        }
    },
    'poetry': {
        'mappings': {
            'properties': {
                'author': {'type': 'keyword'},
                'category': {'type': 'keyword'},
                'content': {'type': 'text'},
                'created_at': {'type': 'date'},
                'dynasty': {'type': 'keyword'},
                'lang': {'type': 'keyword'},
                'tags': {'type': 'keyword'},
                'title': {'type': 'text'}
            }
        }
    },
    'product': {
        'mappings': {
            'properties': {
                'brand': {'type': 'keyword'},
                'category': {'type': 'keyword'},
                'created_at': {'type': 'date'},
                'desc': {'type': 'text', 'analyzer': 'ik_smart'},
                'lang': {'type': 'keyword'},
                'name': {'type': 'text', 'analyzer': 'ik_smart'},
                'price': {'type': 'double'},
                'product_category': {'type': 'keyword'},
                'tags': {'type': 'keyword'},
                'year': {'type': 'integer'}
            }
        }
    },
    'movie': {
        'mappings': {
            'properties': {
                'category': {'type': 'keyword'},
                'created_at': {'type': 'date'},
                'genres': {'type': 'keyword'},
                'lang': {'type': 'keyword'},
                'rating': {'type': 'double'},
                'region': {'type': 'keyword'},
                'summary': {'type': 'text', 'analyzer': 'ik_smart'},
                'tags': {'type': 'keyword'},
                'title': {'type': 'text', 'analyzer': 'ik_smart'},
                'year': {'type': 'integer'}
            }
        }
    },
    'hotel': {
        'mappings': {
            'properties': {
                'countryCode': {'type': 'keyword'},
                'countryName': {'type': 'keyword'},
                'cityName': {'type': 'text', 'analyzer': 'standard'},
                'hotelCode': {'type': 'keyword'},
                'hotelRating': {'type': 'keyword'},
                'address': {'type': 'text', 'analyzer': 'standard'},
                'attractions': {'type': 'text', 'analyzer': 'standard'},
                'description': {'type': 'text', 'analyzer': 'standard'},
                'faxNumber': {'type': 'keyword'},
                'hotelFacilities': {'type': 'text', 'analyzer': 'standard'},
                'geoLocation': {'type': 'geo_point'},
                'phoneNumber': {'type': 'keyword'},
                'pinCode': {'type': 'keyword'},
                'hotelWebsiteUrl': {'type': 'keyword'}
            }
        }
    }
}

INDEX_PREFIX_1 = 'eslearn1'