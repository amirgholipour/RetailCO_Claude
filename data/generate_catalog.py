"""
Generate a 10,000-row product catalog CSV for RetailCo.

Usage:
    python data/generate_catalog.py

Output:
    data/catalog.csv

Requires:
    pip install faker
"""

import csv
import os
import random
import sys

from faker import Faker

fake = Faker("en_AU")
Faker.seed(42)
random.seed(42)

# ── Category definitions ─────────────────────────────────────────────────────
# Each category has 1 000 products.  Fields:
#   prefix        – ID prefix  (e.g. APRL-0001)
#   subcategories – list of subcategory names
#   price_range   – (min, max) in AUD
#   weight_range  – (min, max) in kg
#   brands        – realistic Australian / international brand pool
#   names         – per-subcategory product name templates

CATEGORIES = {
    "Apparel": {
        "prefix": "APRL",
        "subcategories": ["Tees", "Jackets", "Jeans", "Dresses", "Socks", "Hats"],
        "price_range": (15, 300),
        "weight_range": (0.05, 3.0),
        "brands": [
            "Cotton On", "Bonds", "Country Road", "R.M. Williams",
            "Lorna Jane", "Rip Curl", "Billabong", "Nike", "Adidas",
            "Uniqlo", "H&M", "Zara", "Levi's", "Tommy Hilfiger",
            "Ralph Lauren", "The North Face",
        ],
        "names": {
            "Tees": [
                "Classic Crew Tee", "V-Neck Essential Tee", "Graphic Print Tee",
                "Pocket Tee", "Striped Casual Tee", "Oversized Fit Tee",
                "Slim Fit Tee", "Cotton Blend Tee", "Performance Tee",
                "Vintage Wash Tee", "Henley Tee", "Longline Tee",
            ],
            "Jackets": [
                "Puffer Jacket", "Denim Jacket", "Bomber Jacket", "Rain Jacket",
                "Fleece Zip-Up", "Windbreaker", "Quilted Vest", "Leather Jacket",
                "Softshell Jacket", "Hooded Parka", "Trench Coat", "Track Jacket",
            ],
            "Jeans": [
                "Slim Fit Jeans", "Straight Leg Jeans", "Skinny Jeans",
                "Relaxed Fit Jeans", "Bootcut Jeans", "High-Rise Jeans",
                "Distressed Jeans", "Stretch Denim Jeans", "Cropped Jeans",
                "Wide Leg Jeans", "Tapered Jeans", "Raw Denim Jeans",
            ],
            "Dresses": [
                "Maxi Dress", "Midi Wrap Dress", "Shirt Dress",
                "Knit Bodycon Dress", "Floral Sundress", "Linen Shift Dress",
                "Evening Gown", "Casual Tunic Dress", "A-Line Dress",
                "Pleated Dress", "Off-Shoulder Dress", "Tiered Dress",
            ],
            "Socks": [
                "Ankle Socks 3-Pack", "Crew Socks 5-Pack", "Athletic Socks",
                "Merino Wool Socks", "No-Show Socks", "Compression Socks",
                "Hiking Socks", "Dress Socks", "Thermal Socks", "Bamboo Socks",
            ],
            "Hats": [
                "Baseball Cap", "Bucket Hat", "Beanie", "Wide Brim Sun Hat",
                "Trucker Cap", "Fedora", "Straw Hat", "Snapback", "Visor",
                "Knit Beanie", "Akubra-Style Hat", "Surf Hat",
            ],
        },
    },
    "Electronics": {
        "prefix": "ELECT",
        "subcategories": ["Headphones", "Speakers", "Cameras", "Tablets", "Watches"],
        "price_range": (20, 2000),
        "weight_range": (0.05, 5.0),
        "brands": [
            "Sony", "Samsung", "Apple", "Bose", "JBL",
            "Canon", "Nikon", "Microsoft", "Garmin", "Fitbit",
            "LG", "Panasonic", "Sennheiser", "Beats", "Huawei",
            "Xiaomi", "GoPro", "DJI",
        ],
        "names": {
            "Headphones": [
                "Over-Ear Studio Headphones", "Wireless Earbuds", "Sport Earbuds",
                "Bluetooth Neckband", "True Wireless Pro", "Gaming Headset",
                "Hi-Res Audio Headphones", "Kids Headphones",
                "Bone Conduction Headphones", "Open-Back Headphones",
            ],
            "Speakers": [
                "Portable Bluetooth Speaker", "Smart Home Speaker", "Soundbar",
                "Bookshelf Speakers", "Waterproof Speaker", "Party Speaker",
                "Mini Speaker", "Wi-Fi Multi-Room Speaker", "Outdoor Speaker",
                "Desktop Speaker",
            ],
            "Cameras": [
                "Action Camera", "Instant Camera", "Mirrorless Camera",
                "Webcam HD", "Trail Camera", "Dash Cam", "Drone Camera",
                "Security Camera", "Vlogging Camera", "Compact Camera",
            ],
            "Tablets": [
                "10-inch Tablet", "8-inch Mini Tablet", "Drawing Tablet",
                "Kids Learning Tablet", "Pro Tablet with Stylus",
                "E-Reader Tablet", "Rugged Tablet", "Gaming Tablet",
                "Tablet with Keyboard", "Budget Tablet",
            ],
            "Watches": [
                "Smartwatch Pro", "Fitness Tracker", "Classic Digital Watch",
                "GPS Running Watch", "Dive Watch", "Hybrid Smartwatch",
                "Kids Smartwatch", "Sleep Tracker Watch",
                "Outdoor Adventure Watch", "Fashion Smartwatch",
            ],
        },
    },
    "Home": {
        "prefix": "HOME",
        "subcategories": ["Candles", "Cushions", "Frames", "Rugs", "Lamps"],
        "price_range": (10, 500),
        "weight_range": (0.1, 15.0),
        "brands": [
            "Adairs", "Freedom", "Kmart Home", "Target Home", "IKEA",
            "West Elm", "Pottery Barn", "Sheridan", "Pillow Talk",
            "Temple & Webster", "Bed Bath N' Table", "Early Settler",
        ],
        "names": {
            "Candles": [
                "Soy Wax Candle", "Scented Pillar Candle", "Tealight Set 12-Pack",
                "Luxury Jar Candle", "Beeswax Candle", "Citronella Outdoor Candle",
                "Floating Candles", "Candle Gift Set", "Meditation Candle",
                "3-Wick Candle",
            ],
            "Cushions": [
                "Velvet Cushion", "Outdoor Cushion", "Floor Cushion",
                "Lumbar Support Cushion", "Decorative Throw Pillow",
                "Memory Foam Cushion", "Linen Cushion", "Boho Tassel Cushion",
                "Seat Pad Cushion", "Bolster Cushion",
            ],
            "Frames": [
                "Photo Frame 5x7", "Gallery Frame Set", "Floating Frame",
                "Collage Frame", "Digital Photo Frame", "A3 Poster Frame",
                "Shadow Box Frame", "Clip Frame", "Wooden Photo Frame",
                "Multi-Aperture Frame",
            ],
            "Rugs": [
                "Shag Rug", "Outdoor Rug", "Runner Rug", "Round Area Rug",
                "Jute Rug", "Washable Rug", "Persian Style Rug",
                "Kids Play Rug", "Bathroom Rug Set", "Entry Mat",
            ],
            "Lamps": [
                "Table Lamp", "Floor Lamp", "Desk Lamp LED", "Bedside Lamp",
                "Salt Lamp", "Clip-On Reading Lamp", "Tripod Floor Lamp",
                "Touch Lamp", "Smart LED Lamp", "Pendant Lamp",
            ],
        },
    },
    "Sports": {
        "prefix": "SPORT",
        "subcategories": ["Yoga Mats", "Dumbbells", "Bikes", "Rackets"],
        "price_range": (15, 1500),
        "weight_range": (0.2, 25.0),
        "brands": [
            "Nike", "Adidas", "Under Armour", "Puma", "Asics",
            "Reebok", "Lululemon", "Rebel Sport", "2XU", "Speedo",
            "Wilson", "Yonex", "Callaway", "Head", "Merida",
        ],
        "names": {
            "Yoga Mats": [
                "Standard Yoga Mat", "Travel Yoga Mat", "Extra Thick Yoga Mat",
                "Cork Yoga Mat", "Hot Yoga Mat", "Kids Yoga Mat",
                "Alignment Yoga Mat", "Eco-Friendly Mat", "Premium Grip Mat",
                "Foldable Yoga Mat",
            ],
            "Dumbbells": [
                "Neoprene Dumbbell Set", "Adjustable Dumbbell", "Hex Dumbbell Pair",
                "Rubber Dumbbell", "Chrome Dumbbell", "Kettlebell",
                "Dumbbell Rack Set", "Mini Dumbbell 1kg", "Heavy Dumbbell 20kg",
                "Cast Iron Dumbbell",
            ],
            "Bikes": [
                "Mountain Bike", "Road Bike", "Hybrid City Bike", "Folding Bike",
                "Electric Bike", "Kids Bike", "BMX Bike", "Exercise Bike",
                "Cruiser Bike", "Gravel Bike",
            ],
            "Rackets": [
                "Tennis Racket", "Badminton Racket", "Squash Racket",
                "Table Tennis Bat", "Racket Set with Balls", "Junior Tennis Racket",
                "Pro Badminton Racket", "Beach Tennis Racket", "Pickleball Paddle",
                "Racket Bag",
            ],
        },
    },
    "Beauty": {
        "prefix": "BEAUTY",
        "subcategories": ["Skincare", "Makeup", "Fragrances", "Hair Care"],
        "price_range": (8, 350),
        "weight_range": (0.02, 1.0),
        "brands": [
            "Aesop", "Jurlique", "Mecca", "Napoleon Perdis", "Grown Alchemist",
            "The Ordinary", "Clinique", "Estee Lauder", "MAC", "L'Oreal",
            "Maybelline", "NARS", "Charlotte Tilbury", "Fenty Beauty",
            "Kiehl's", "La Mer",
        ],
        "names": {
            "Skincare": [
                "Moisturiser SPF30", "Vitamin C Serum", "Gentle Cleanser",
                "Night Cream", "Eye Cream", "Face Mask Set",
                "Exfoliating Scrub", "Hydrating Toner", "Retinol Serum",
                "Hyaluronic Acid Gel",
            ],
            "Makeup": [
                "Foundation", "Mascara", "Lipstick Set", "Eyeshadow Palette",
                "Concealer", "Blush", "Setting Spray", "Brow Pencil",
                "Primer", "Highlighter",
            ],
            "Fragrances": [
                "Eau de Parfum 50ml", "Eau de Toilette 100ml", "Body Mist",
                "Perfume Gift Set", "Roll-On Perfume", "Cologne",
                "Fragrance Sampler", "Solid Perfume", "Hair Mist", "Room Spray",
            ],
            "Hair Care": [
                "Shampoo 500ml", "Conditioner 500ml", "Hair Mask",
                "Leave-In Treatment", "Hair Oil", "Dry Shampoo",
                "Heat Protectant", "Hair Serum", "Curl Cream",
                "Volumising Mousse",
            ],
        },
    },
    "Kitchen": {
        "prefix": "KITCH",
        "subcategories": ["Blenders", "Knives", "Pans", "Coffee Makers"],
        "price_range": (15, 800),
        "weight_range": (0.3, 10.0),
        "brands": [
            "Breville", "KitchenAid", "Tefal", "Scanpan", "Sunbeam",
            "De'Longhi", "Cuisinart", "Wusthof", "Nespresso", "Vitamix",
            "Smeg", "Bialetti", "Lodge", "Pyrex", "OXO",
        ],
        "names": {
            "Blenders": [
                "Personal Blender", "High-Speed Blender", "Immersion Blender",
                "Smoothie Maker", "Bullet Blender", "Commercial Blender",
                "Portable Blender", "Soup Maker Blender", "Blender with Bowls",
                "Blender Set",
            ],
            "Knives": [
                "Chef Knife 20cm", "Knife Block Set", "Paring Knife",
                "Bread Knife", "Santoku Knife", "Steak Knife Set",
                "Utility Knife", "Cleaver", "Carving Knife", "Knife Sharpener",
            ],
            "Pans": [
                "Non-Stick Frying Pan", "Cast Iron Skillet", "Wok",
                "Saucepan Set", "Griddle Pan", "Crepe Pan", "Saute Pan",
                "Omelette Pan", "Deep Frying Pan", "Pan Set 5-Piece",
            ],
            "Coffee Makers": [
                "Espresso Machine", "French Press", "Drip Coffee Maker",
                "Pod Coffee Machine", "Cold Brew Maker", "Pour Over Set",
                "Moka Pot", "Coffee Grinder", "Milk Frother",
                "Travel Coffee Maker",
            ],
        },
    },
    "Office": {
        "prefix": "OFFIC",
        "subcategories": ["Desks", "Chairs", "Monitors", "Keyboards"],
        "price_range": (25, 1500),
        "weight_range": (0.2, 40.0),
        "brands": [
            "Officeworks", "Ergotron", "Herman Miller", "Steelcase", "Logitech",
            "Dell", "LG", "BenQ", "Razer", "Corsair",
            "IKEA", "Autonomous", "FlexiSpot", "Keychron", "Ducky",
        ],
        "names": {
            "Desks": [
                "Standing Desk", "Corner Desk", "Computer Desk", "Writing Desk",
                "L-Shaped Desk", "Adjustable Desk", "Compact Desk",
                "Executive Desk", "Folding Desk", "Gaming Desk",
            ],
            "Chairs": [
                "Ergonomic Office Chair", "Mesh Task Chair", "Executive Chair",
                "Standing Desk Stool", "Kneeling Chair", "Ball Chair",
                "Reclining Office Chair", "Drafting Chair", "Conference Chair",
                "Gaming Chair",
            ],
            "Monitors": [
                "27-inch 4K Monitor", "24-inch Full HD Monitor",
                "34-inch Ultrawide", "Portable Monitor 15-inch",
                "Curved Gaming Monitor", "Monitor with Webcam",
                "Touch Screen Monitor", "Monitor Light Bar",
                "32-inch QHD Monitor", "Budget Monitor",
            ],
            "Keyboards": [
                "Mechanical Keyboard", "Wireless Keyboard",
                "Ergonomic Split Keyboard", "Compact 60% Keyboard",
                "Keyboard and Mouse Combo", "Backlit Gaming Keyboard",
                "Bluetooth Multi-Device Keyboard", "Numpad",
                "Keyboard Wrist Rest", "Silent Keyboard",
            ],
        },
    },
    "Toys": {
        "prefix": "TOYS",
        "subcategories": ["Board Games", "Puzzles", "Action Figures", "LEGO"],
        "price_range": (10, 400),
        "weight_range": (0.1, 5.0),
        "brands": [
            "LEGO", "Hasbro", "Mattel", "Ravensburger", "Fisher-Price",
            "Hot Wheels", "Nerf", "Funko", "Playmobil", "Melissa & Doug",
            "VTech", "Moose Toys", "Bluey", "Disney", "Marvel",
        ],
        "names": {
            "Board Games": [
                "Classic Board Game Set", "Strategy Board Game",
                "Family Trivia Game", "Card Game Collection",
                "Cooperative Board Game", "Kids Board Game",
                "Party Game", "Word Game", "Dice Game Set",
                "Travel Board Game",
            ],
            "Puzzles": [
                "1000-Piece Jigsaw Puzzle", "3D Puzzle", "Wooden Puzzle",
                "Kids Puzzle 100pc", "Puzzle Mat", "Rubik's Cube",
                "Metal Brain Teaser", "Floor Puzzle", "Puzzle Book",
                "500-Piece Puzzle",
            ],
            "Action Figures": [
                "Superhero Figure", "Dinosaur Figure Set",
                "Robot Action Figure", "Animal Figure Collection",
                "Space Explorer Figure", "Ninja Figure",
                "Army Soldiers Set", "Wrestling Figures",
                "Fantasy Character Set", "Poseable Figure",
            ],
            "LEGO": [
                "Building Block Set 500pc", "Castle Building Set",
                "Vehicle Building Kit", "Space Station Set",
                "City Building Set", "Technic Build Set",
                "Mini Figure Collection", "Architecture Set",
                "Robot Building Kit", "Animal Building Set",
            ],
        },
    },
    "Outdoor": {
        "prefix": "OUTDR",
        "subcategories": ["Tents", "Backpacks", "Fishing Gear", "BBQ"],
        "price_range": (20, 1200),
        "weight_range": (0.3, 30.0),
        "brands": [
            "Kathmandu", "BCF", "Coleman", "Osprey", "Black Wolf",
            "Weber", "OZtrail", "Sea to Summit", "Shimano", "Daiwa",
            "The North Face", "Patagonia", "Arc'teryx", "MSR", "Big Agnes",
        ],
        "names": {
            "Tents": [
                "2-Person Tent", "4-Person Family Tent", "Pop-Up Tent",
                "Swag", "Beach Shelter", "Hiking Tent Ultralight",
                "Roof Top Tent", "Dome Tent", "Canvas Tent", "Instant Tent",
            ],
            "Backpacks": [
                "Daypack 25L", "Hiking Backpack 50L", "Travel Backpack",
                "Hydration Pack", "Laptop Backpack", "Kids Backpack",
                "Dry Bag Backpack", "Ultralight Pack", "Camera Backpack",
                "Roll-Top Backpack",
            ],
            "Fishing Gear": [
                "Fishing Rod Combo", "Tackle Box", "Fishing Reel",
                "Bait Set", "Fishing Line 300m", "Rod Holder",
                "Fish Finder", "Landing Net", "Fishing Hat",
                "Lure Collection",
            ],
            "BBQ": [
                "Portable BBQ", "4-Burner Gas BBQ", "Charcoal BBQ",
                "Smoker", "BBQ Tool Set", "Pizza Oven",
                "Electric BBQ", "Camping Stove", "BBQ Cover",
                "Rotisserie Kit",
            ],
        },
    },
    "Pets": {
        "prefix": "PETS",
        "subcategories": ["Dog Food", "Cat Toys", "Fish Tanks", "Bird Cages"],
        "price_range": (5, 500),
        "weight_range": (0.05, 30.0),
        "brands": [
            "Royal Canin", "Advance", "Black Hawk", "Ivory Coat", "Ziwi Peak",
            "Kong", "Hagen", "Aqua One", "Petbarn", "My Pet Warehouse",
            "Pedigree", "Whiskas", "Hill's Science Diet", "Open Farm", "Catit",
        ],
        "names": {
            "Dog Food": [
                "Dry Dog Food 10kg", "Wet Dog Food 12-Pack", "Puppy Food",
                "Senior Dog Food", "Grain-Free Dog Food", "Dog Treats",
                "Dental Chews", "Dog Food Topper", "Raw Dog Food",
                "Diet Dog Food",
            ],
            "Cat Toys": [
                "Feather Wand Toy", "Laser Pointer", "Catnip Mouse",
                "Cat Tunnel", "Interactive Cat Toy", "Scratching Post",
                "Cat Ball Set", "Puzzle Feeder", "Cat Tree",
                "Fishing Rod Toy",
            ],
            "Fish Tanks": [
                "Starter Fish Tank 20L", "Aquarium Kit 60L", "Betta Tank",
                "Fish Bowl", "Aquarium Filter", "LED Aquarium Light",
                "Fish Tank Heater", "Aquarium Gravel", "Fish Net",
                "Aquarium Stand",
            ],
            "Bird Cages": [
                "Small Bird Cage", "Large Parrot Cage", "Flight Cage",
                "Travel Bird Carrier", "Cage Accessories Set", "Bird Perch",
                "Seed Feeder", "Bird Bath", "Nesting Box", "Cage Cover",
            ],
        },
    },
}

# ── Description building blocks ──────────────────────────────────────────────
# We use faker + these pools to produce unique, varied descriptions.

_QUALITY = [
    "Premium", "High-quality", "Durable", "Professional-grade", "Stylish",
    "Comfortable", "Versatile", "Eco-friendly", "Lightweight", "Heavy-duty",
    "Elegant", "Modern", "Classic", "Affordable", "Luxurious", "Reliable",
    "Top-rated", "Best-selling", "Award-winning", "Australian-favourite",
]

_BENEFIT = {
    "Apparel": [
        "keeps you comfortable all day long",
        "crafted from premium breathable fabric",
        "pairs effortlessly with any outfit",
        "features a relaxed, contemporary fit",
        "designed for the Australian climate",
        "machine washable for easy care",
        "available in a range of colours",
        "combines style with everyday practicality",
    ],
    "Electronics": [
        "delivers crystal-clear sound and performance",
        "features the latest wireless technology",
        "built for both work and play",
        "offers exceptional battery life",
        "connects seamlessly to all your devices",
        "packed with smart features and sensors",
        "engineered for audiophiles and casual users alike",
        "comes with a comprehensive manufacturer warranty",
    ],
    "Home": [
        "adds warmth and character to any room",
        "crafted from sustainable, natural materials",
        "designed to complement modern Australian interiors",
        "easy to clean and maintain",
        "makes a thoughtful gift for any occasion",
        "brings a touch of elegance to your living space",
        "hand-finished by skilled artisans",
        "blends seamlessly with any decor style",
    ],
    "Sports": [
        "engineered for peak athletic performance",
        "suitable for beginners and seasoned athletes alike",
        "built to withstand intense training sessions",
        "helps you reach your fitness goals faster",
        "designed with ergonomic comfort in mind",
        "tested in Australian outdoor conditions",
        "lightweight yet incredibly strong",
        "perfect for home gym or studio use",
    ],
    "Beauty": [
        "nourishes and revitalises your skin",
        "formulated with natural botanical extracts",
        "dermatologically tested and approved",
        "absorbs quickly without greasy residue",
        "delivers visible results in just weeks",
        "enriched with vitamins and antioxidants",
        "cruelty-free and sustainably packaged",
        "a salon-quality formula for everyday use",
    ],
    "Kitchen": [
        "makes meal preparation faster and easier",
        "crafted from food-grade, long-lasting materials",
        "a must-have for any home chef",
        "heats evenly for consistent cooking results",
        "designed for daily use in busy kitchens",
        "easy to clean and dishwasher safe",
        "combines professional quality with home convenience",
        "backed by a multi-year manufacturer warranty",
    ],
    "Office": [
        "promotes better posture and productivity",
        "built for long hours of comfortable use",
        "features a sleek, space-saving design",
        "assembles quickly with included tools",
        "ideal for home offices and shared workspaces",
        "adjustable to suit any user preference",
        "reduces strain during extended work sessions",
        "pairs perfectly with modern office setups",
    ],
    "Toys": [
        "sparks creativity and imaginative play",
        "provides hours of family entertainment",
        "made from safe, non-toxic materials",
        "suitable for children and adults alike",
        "an ideal birthday or holiday gift",
        "encourages problem-solving and teamwork",
        "vibrant colours and detailed construction",
        "designed to be played with again and again",
    ],
    "Outdoor": [
        "built tough for Australian conditions",
        "perfect for weekend camping adventures",
        "lightweight and easy to transport",
        "weather-resistant and UV protected",
        "trusted by outdoor enthusiasts across Australia",
        "sets up quickly so you spend more time enjoying nature",
        "compact enough to fit in any boot or pack",
        "designed for reliability in remote locations",
    ],
    "Pets": [
        "keeps your pet happy, healthy, and active",
        "made from pet-safe, durable materials",
        "recommended by Australian veterinarians",
        "easy to set up and maintain",
        "provides enrichment and mental stimulation",
        "formulated for optimal pet nutrition",
        "loved by pets and trusted by owners",
        "designed with your pet's wellbeing in mind",
    ],
}

# Colour / variant suffixes to add name variety
_SUFFIXES = [
    "", "", "", "",  # weighted toward no suffix
    " - Black", " - White", " - Blue", " - Grey", " - Red",
    " - Green", " - Navy", " - Charcoal", " - Natural",
    " - Large", " - Medium", " - Small",
    " - Pro", " - Lite", " - Plus", " - Set",
]


def _generate_description(name: str, category: str, brand: str) -> str:
    """Build a unique 1-2 sentence description using faker and curated pools."""
    quality = random.choice(_QUALITY)
    benefit = random.choice(_BENEFIT[category])
    # Use faker for a short unique hook
    hook = fake.sentence(nb_words=random.randint(4, 7)).rstrip(".")
    return f"{quality} {name.lower()} by {brand} — {benefit}. {hook}."


# ── Main generation ──────────────────────────────────────────────────────────

def main() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "catalog.csv")

    fieldnames = [
        "product_id", "name", "category", "subcategory",
        "stock", "price_aud", "description", "brand", "rating", "weight_kg",
    ]

    rows: list[dict] = []

    # ── Fixed interview-spec products ────────────────────────────────────
    rows.append({
        "product_id": "TSHIRT-01",
        "name": "Classic White Tee",
        "category": "Apparel",
        "subcategory": "Tees",
        "stock": 450,
        "price_aud": 35.00,
        "description": (
            "Premium classic white tee by Cotton On — crafted from 100% organic "
            "cotton for all-day comfort. A wardrobe essential that pairs "
            "effortlessly with jeans or chinos."
        ),
        "brand": "Cotton On",
        "rating": 4.5,
        "weight_kg": 0.2,
    })
    rows.append({
        "product_id": "ELECT-05",
        "name": "Noise-Cancelling Headphones",
        "category": "Electronics",
        "subcategory": "Headphones",
        "stock": 12,
        "price_aud": 299.00,
        "description": (
            "Professional-grade noise-cancelling headphones by Sony with adaptive "
            "sound control. Enjoy up to 30 hours of wireless playback with "
            "studio-quality audio."
        ),
        "brand": "Sony",
        "rating": 4.8,
        "weight_kg": 0.35,
    })

    total = 2
    print("Generating 10,000-row product catalog...")
    print(f"  Added {total} fixed interview-spec products (TSHIRT-01, ELECT-05)")

    # ── Generate 1 000 products per category ─────────────────────────────
    for cat_name, cat_cfg in CATEGORIES.items():
        prefix = cat_cfg["prefix"]
        subcats = cat_cfg["subcategories"]
        price_min, price_max = cat_cfg["price_range"]
        weight_min, weight_max = cat_cfg["weight_range"]
        brands = cat_cfg["brands"]
        name_pool = cat_cfg["names"]  # dict[subcategory] -> list[str]

        # Determine how many to generate (account for fixed products)
        if cat_name == "Apparel":
            generate_count = 999   # 1 fixed Apparel product
        elif cat_name == "Electronics":
            generate_count = 999   # 1 fixed Electronics product
        else:
            generate_count = 1000

        # Evenly distribute across subcategories, remainder to first ones
        per_sub = generate_count // len(subcats)
        remainder = generate_count % len(subcats)

        idx = 1  # 1-based counter within category
        for sc_i, subcat in enumerate(subcats):
            count = per_sub + (1 if sc_i < remainder else 0)
            sc_names = name_pool[subcat]

            for _ in range(count):
                product_id = f"{prefix}-{idx:04d}"
                idx += 1

                base_name = random.choice(sc_names)
                suffix = random.choice(_SUFFIXES)
                full_name = f"{base_name}{suffix}"

                brand = random.choice(brands)

                # Price — skew toward the lower-mid range for realism
                if random.random() < 0.60:
                    price = random.uniform(
                        price_min, price_min + (price_max - price_min) * 0.40
                    )
                else:
                    price = random.uniform(price_min, price_max)
                price = round(price, 2)

                # Stock — ~5 % out of stock
                if random.random() < 0.05:
                    stock = 0
                else:
                    stock = random.choices(
                        [random.randint(1, 50),
                         random.randint(50, 500),
                         random.randint(500, 1000)],
                        weights=[30, 50, 20],
                    )[0]

                # Rating — skew toward 3.0-5.0
                if random.random() < 0.80:
                    rating = round(random.uniform(3.0, 5.0), 1)
                else:
                    rating = round(random.uniform(1.0, 5.0), 1)

                weight = round(random.uniform(weight_min, weight_max), 2)
                description = _generate_description(full_name, cat_name, brand)

                rows.append({
                    "product_id": product_id,
                    "name": full_name,
                    "category": cat_name,
                    "subcategory": subcat,
                    "stock": stock,
                    "price_aud": price,
                    "description": description,
                    "brand": brand,
                    "rating": rating,
                    "weight_kg": weight,
                })

                total += 1
                if total % 1000 == 0:
                    print(f"  Progress: {total:,} / 10,000 rows generated...")

    # Sanity check
    assert len(rows) == 10_000, f"Expected 10,000 rows, got {len(rows)}"

    # ── Write CSV ────────────────────────────────────────────────────────
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            # Ensure price is formatted to 2 decimal places
            row["price_aud"] = f"{float(row['price_aud']):.2f}"
            writer.writerow(row)

    print(f"Done! Wrote {len(rows):,} rows to {output_path}")


if __name__ == "__main__":
    main()
