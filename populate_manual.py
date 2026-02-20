import pymongo

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["blindbus"]

# Clear existing data properly
print("🧹 Clearing existing data...")
db.buses.delete_many({})
db.stops.delete_many({})

# Drop any old indexes that might conflict
db.buses.drop_indexes()
db.stops.drop_indexes()

print("🚀 Populating database with real BMTC routes...\n")

routes = [
    {
        "busNumber": "335",
        "routeName": "Kempegowda Bus Station to Electronic City",
        "busType": "Regular",
        "stops": [
            {"name": "Kempegowda Bus Station", "order": 1, "lat": 12.9777, "lng": 77.5713},
            {"name": "Town Hall", "order": 2, "lat": 12.9634, "lng": 77.5769},
            {"name": "Lalbagh", "order": 3, "lat": 12.9507, "lng": 77.5847},
            {"name": "Jayanagar", "order": 4, "lat": 12.9299, "lng": 77.5835},
            {"name": "BTM Layout", "order": 5, "lat": 12.9166, "lng": 77.6101},
            {"name": "Silk Board", "order": 6, "lat": 12.9177, "lng": 77.6219},
            {"name": "HSR Layout", "order": 7, "lat": 12.9120, "lng": 77.6446},
            {"name": "Kudlu Gate", "order": 8, "lat": 12.8915, "lng": 77.6485},
            {"name": "Electronic City Phase 1", "order": 9, "lat": 12.8458, "lng": 77.6604},
            {"name": "Electronic City", "order": 10, "lat": 12.8399, "lng": 77.6770}
        ]
    },
    {
        "busNumber": "500",
        "routeName": "Kempegowda Bus Station to Yelahanka",
        "busType": "Vajra",
        "stops": [
            {"name": "Kempegowda Bus Station", "order": 1, "lat": 12.9777, "lng": 77.5713},
            {"name": "Mekhri Circle", "order": 2, "lat": 13.0322, "lng": 77.5872},
            {"name": "Hebbal", "order": 3, "lat": 13.0358, "lng": 77.5970},
            {"name": "BEL Circle", "order": 4, "lat": 13.0554, "lng": 77.5785},
            {"name": "Jalahalli Cross", "order": 5, "lat": 13.0522, "lng": 77.5436},
            {"name": "Yeshwanthpur", "order": 6, "lat": 13.0233, "lng": 77.5503},
            {"name": "Mathikere", "order": 7, "lat": 13.0317, "lng": 77.5645},
            {"name": "Yelahanka", "order": 8, "lat": 13.1009, "lng": 77.5962}
        ]
    },
    {
        "busNumber": "201",
        "routeName": "Shivajinagar to Jayanagar",
        "busType": "Regular",
        "stops": [
            {"name": "Shivajinagar", "order": 1, "lat": 12.9834, "lng": 77.6070},
            {"name": "MG Road", "order": 2, "lat": 12.9766, "lng": 77.6060},
            {"name": "Richmond Circle", "order": 3, "lat": 12.9683, "lng": 77.6019},
            {"name": "Shanti Nagar", "order": 4, "lat": 12.9616, "lng": 77.5830},
            {"name": "Lalbagh", "order": 5, "lat": 12.9507, "lng": 77.5847},
            {"name": "Jayanagar", "order": 6, "lat": 12.9299, "lng": 77.5835}
        ]
    }
]

# Create unique index on busNumber (this is good, not causing the error)
db.buses.create_index("busNumber", unique=True)

for route in routes:
    try:
        result = db.buses.insert_one(route)
        print(f"✅ Added route {route['busNumber']}: {route['routeName']}")
    except Exception as e:
        print(f"❌ Failed to add route {route['busNumber']}: {e}")

# Also populate stops collection for nearby stops feature
print("\n📍 Creating stops collection...")
for route in routes:
    for stop in route["stops"]:
        stop_doc = {
            "name": stop["name"],
            "lat": stop["lat"],
            "lng": stop["lng"],
            "buses": [{"busNumber": route["busNumber"], "routeName": route["routeName"]}]
        }
        try:
            # Use update with upsert to avoid duplicates
            db.stops.update_one(
                {"name": stop["name"]},
                {"$set": {"lat": stop["lat"], "lng": stop["lng"]},
                 "$addToSet": {"buses": {"busNumber": route["busNumber"], "routeName": route["routeName"]}}},
                upsert=True
            )
        except Exception as e:
            print(f"  ⚠️ Stop {stop['name']}: {e}")

print("\n" + "="*50)
print("🎉 Database population complete!")
print("="*50)
print(f"\n📈 Database Summary:")
print(f"   Total Routes: {db.buses.count_documents({})}")
print(f"   Total Stops: {db.stops.count_documents({})}")
print("\n✅ Database ready for use!")