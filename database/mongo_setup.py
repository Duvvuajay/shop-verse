from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client['ecommerce']
products_collection = db['products']

products_collection.delete_many({})

sample_products = [
    # Electronics
    {"_id": "e1", "name": "iPhone 17 Pro", "price": 100000, "description": "Latest iPhone Pro", "category": "Electronics",
     "image": "https://www.apple.com/newsroom/images/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max/article/Apple-iPhone-17-Pro-color-lineup-250909_inline.jpg.large_2x.jpg"},
    {"_id": "e2", "name": "Gaming Laptop", "price": 45000, "description": "High-performance laptop", "category": "Electronics",
     "image": "https://img.freepik.com/premium-photo/laptop-with-sunset-screen_948904-432.jpg"},
    {"_id": "e3", "name": "Tablet", "price": 15000, "description": "10-inch tablet", "category": "Electronics",
     "image": "https://img.freepik.com/premium-photo/tablets-isolated-white-background-8k_1304645-24641.jpg"},
    {"_id": "e4", "name": "Headphones", "price": 1200, "description": "Wireless headphones", "category": "Electronics",
     "image": "https://cdn.pixabay.com/photo/2023/05/27/08/20/headphones-8021022_960_720.jpg"},
    {"_id": "e5", "name": "Smartwatch", "price": 3000, "description": "Fitness smartwatch", "category": "Electronics",
     "image": "https://m.media-amazon.com/images/I/61ZjlBOp+rL.jpg"},

    # Fashion
    {"_id": "f1", "name": "RCB T-Shirt", "price": 3999, "description": "Virat Kohli RCB Jersey", "category": "Fashion",
     "image": "https://theekchhoo.com/wp-content/uploads/2025/05/New-RCB-Jersey-2025-Virat-18-Tshirt-for-KidsMenBoys.jpg"},

    {"_id": "f2", "name": "Jeans", "price": 1200, "description": "Slim fit jeans", "category": "Fashion",
     "image": "https://image.freepik.com/free-photo/jeans_1203-8093.jpg"},
    {"_id": "f3", "name": "Saree", "price": 1800, "description": "Traditional saree", "category": "Fashion",
     "image": "https://cdn.pixabay.com/photo/2022/11/20/06/31/woman-7603569_1280.jpg"},

    # Groceries
    {"_id": "g1", "name": "Basmati Rice", "price": 60, "description": "Premium basmati rice", "category": "Groceries",
     "image": "https://5.imimg.com/data5/SELLER/Default/2022/8/GV/MW/WS/46819356/supreme-traditional-basmati-rice-1000x1000.jpg"},
    {"_id": "g2", "name": "Wheat Flour", "price": 40, "description": "Atta wheat flour", "category": "Groceries",
     "image": "https://www.shutterstock.com/shutterstock/photos/299097854/display_1500/stock-photo-whole-flour-in-brown-craft-paper-bag-with-bowl-isolated-on-white-background-299097854.jpg"},
    {"_id": "g3", "name": "Sugar", "price": 45, "description": "Refined sugar sack", "category": "Groceries",
     "image": "https://thumbs.dreamstime.com/z/sugar-sack-isolated-white-background-white-sugar-burlap-sack-sugar-jute-bag-sugar-sack-isolated-white-201598053.jpg"},
]

products_collection.insert_many(sample_products)
print("✅ ALL YOUR SPECIFIC IMAGE URLS LOADED - Smartphone/Tshirt/Smartwatch corrected!")
