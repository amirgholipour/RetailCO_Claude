"""Generate 50 RAGAS evaluation test triples for RetailCo AI Agent."""
import json
from pathlib import Path

OUTPUT = Path("data/ragas_testset.json")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

TESTSET = [
    # === POLICY QUESTIONS (20) ===
    {
        "question": "Can I return headphones I bought 2 weeks ago?",
        "ground_truth": "Yes, returns are accepted within 30 days of purchase. However, all electronics must be in original packaging to be eligible for a refund.",
        "contexts": ["Returns are accepted within 30 days of purchase. Gold Status members receive free return shipping on all items. All electronics must be in original packaging to be eligible for a refund."],
    },
    {
        "question": "What is the return policy?",
        "ground_truth": "Returns are accepted within 30 days of purchase. Items must be unused and in original condition with tags attached. Proof of purchase is required. Gold Status members receive free return shipping.",
        "contexts": ["Returns are accepted within 30 days of purchase. Gold Status members receive free return shipping on all items. All electronics must be in original packaging to be eligible for a refund.", "Items must be unused and in their original condition with all tags attached.", "Proof of purchase (receipt or order confirmation email) is required for all returns."],
    },
    {
        "question": "How much does shipping cost?",
        "ground_truth": "Standard shipping within Australia is $9.95 AUD for orders under $100. Orders over $100 get free standard shipping. Gold Status members get free shipping on all orders.",
        "contexts": ["Standard shipping within Australia is $9.95 AUD for orders under $100.", "FREE standard shipping on all orders over $100 AUD.", "Gold Status members receive FREE shipping on all orders regardless of value."],
    },
    {
        "question": "Do you ship to New Zealand?",
        "ground_truth": "Yes, RetailCo ships to New Zealand. Shipping starts from $14.95 AUD with delivery in 5-10 business days.",
        "contexts": ["RetailCo ships to New Zealand, Singapore, Hong Kong, UK, and USA.", "New Zealand: from $14.95 AUD, delivery 5-10 business days."],
    },
    {
        "question": "What warranty do electronics have?",
        "ground_truth": "Electronics carry a 24-month warranty covering manufacturing defects. Extended Care plans can be purchased for additional coverage.",
        "contexts": ["Electronics carry a 24-month warranty covering manufacturing defects.", "RetailCo Extended Care can be purchased for an additional 12 or 24 months."],
    },
    {
        "question": "How does the loyalty program work?",
        "ground_truth": "RetailCo Rewards is a free loyalty program. Earn 1 point per $1 spent. 100 points = $1 discount. There are three tiers: Standard, Silver Status ($500+ annual spend), and Gold Status ($2000+ annual spend).",
        "contexts": ["RetailCo Rewards is our free loyalty program open to all customers.", "Earn 1 RetailCo Rewards Point for every $1 AUD spent.", "Points can be redeemed at a rate of 100 points = $1 AUD discount."],
    },
    {
        "question": "What are the benefits of Gold Status?",
        "ground_truth": "Gold Status ($2000+ annual spend) includes: 2x point earning rate, free shipping on all orders, free returns, priority support, and exclusive early access to sales events.",
        "contexts": ["Gold Status: $2000+ annual spend. 2x point earning rate, free shipping, free returns, priority support.", "Gold Status members receive exclusive early access to sales events."],
    },
    {
        "question": "Can I get a price match?",
        "ground_truth": "Yes, RetailCo will match any identical product found at a lower price from an Australian retailer. Request must be made within 7 days of purchase. Gold Status members get an additional 10% off the matched price.",
        "contexts": ["RetailCo will match any identical product found at a lower price from an Australian retailer.", "Price match requests must be made within 7 days of purchase.", "Gold Status members receive an additional 10% off the matched price."],
    },
    {
        "question": "How do I report a damaged item?",
        "ground_truth": "Report damaged goods within 48 hours of delivery. Provide photos of the damage and your order number. Contact RetailCo Support at 1300-RETAIL or support@retailco.com.au.",
        "contexts": ["Report damaged or faulty goods within 48 hours of delivery for transit damage.", "Provide photos of the damage and your order number when reporting.", "Contact RetailCo Support at 1300-RETAIL or support@retailco.com.au."],
    },
    {
        "question": "Can I return a sale item?",
        "ground_truth": "Items purchased during regular sales can be returned under the standard 30-day policy. However, items marked 'Final Sale' or 'Clearance - No Returns' are non-refundable.",
        "contexts": ["Items purchased during regular sales events can be returned under standard policy.", "Items marked 'Final Sale' or 'Clearance - No Returns' are non-refundable."],
    },
    {
        "question": "What payment methods do you accept?",
        "ground_truth": "RetailCo accepts Visa, Mastercard, American Express, Apple Pay, Google Pay, Samsung Pay, Afterpay, Zip, PayPal, gift cards, and store credit.",
        "contexts": ["Credit/Debit Cards: Visa, Mastercard, American Express.", "Digital Wallets: Apple Pay, Google Pay, Samsung Pay.", "Buy Now Pay Later: Afterpay, Zip."],
    },
    {
        "question": "Do you have Afterpay?",
        "ground_truth": "Yes, RetailCo offers Afterpay with 4 fortnightly payments on purchases up to $1500 AUD.",
        "contexts": ["Afterpay: 4 fortnightly payments on purchases up to $1500 AUD.", "RetailCo partners with Afterpay and Zip for interest-free payment plans."],
    },
    {
        "question": "How do I cancel my order?",
        "ground_truth": "Online orders can be cancelled within 1 hour of placement. After that, orders enter processing and cannot be cancelled. Cancel via your account at retailco.com.au/orders or call 1300-RETAIL.",
        "contexts": ["Online orders can be cancelled within 1 hour of placement.", "After 1 hour, orders enter processing and cannot be cancelled.", "Cancel online orders via your RetailCo account at retailco.com.au/orders."],
    },
    {
        "question": "What is your privacy policy?",
        "ground_truth": "RetailCo collects personal information to process orders and provide services. Data is stored in Australian data centres with PCI-DSS compliance. RetailCo never sells personal information to third parties. You can request access, correction, or deletion of your data.",
        "contexts": ["RetailCo collects personal information necessary to process orders and provide services.", "All payment processing is PCI-DSS compliant with 256-bit encryption.", "We never sell personal information to third parties."],
    },
    {
        "question": "How long do gift cards last?",
        "ground_truth": "RetailCo gift cards have a minimum 3-year expiry from the date of purchase. They are available in denominations from $10 to $500 AUD and can be used in-store and online.",
        "contexts": ["RetailCo gift cards are available in denominations from $10 to $500 AUD.", "Gift cards have a minimum 3-year expiry from date of purchase."],
    },
    {
        "question": "Can I exchange for a different size?",
        "ground_truth": "Yes, exchanges for a different size or colour are free of charge within 30 days of purchase. Gold Status members can exchange within 60 days.",
        "contexts": ["Exchanges are available within 30 days of purchase.", "Exchanges for a different size or colour are free of charge.", "Gold Status members can exchange items within 60 days."],
    },
    {
        "question": "What are your customer service hours?",
        "ground_truth": "Phone support is available Monday-Friday 8am-8pm and Saturday 9am-5pm AEST at 1300-RETAIL. Email support responds within 24 hours. Live chat is available during business hours.",
        "contexts": ["Phone: 1300-RETAIL (1300-738-245), Monday-Friday 8am-8pm, Saturday 9am-5pm AEST.", "Email: support@retailco.com.au — response within 24 hours.", "Live Chat: Available on retailco.com.au during business hours."],
    },
    {
        "question": "How do I earn rewards points?",
        "ground_truth": "Earn 1 RetailCo Rewards Point per $1 AUD spent. Silver Status earns 1.5x, Gold Status earns 2x. Bonus points are available through birthday bonuses (500 pts), referrals (200 pts), and product reviews (25 pts).",
        "contexts": ["Earn 1 RetailCo Rewards Point for every $1 AUD spent.", "Double Points Days: Earn 2x points on selected dates.", "Birthday Bonus: 500 bonus RetailCo Rewards Points in your birthday month."],
    },
    {
        "question": "Do you have layaway?",
        "ground_truth": "Yes, layaway is available on purchases over $100 AUD. A 20% non-refundable deposit is required, and the remaining balance must be paid within 90 days.",
        "contexts": ["Layaway is available on purchases over $100 AUD.", "A 20% non-refundable deposit is required to place an item on layaway.", "Remaining balance must be paid within 90 days."],
    },
    {
        "question": "How should I care for my electronics?",
        "ground_truth": "Keep electronics away from extreme temperatures and moisture. Use only RetailCo-approved accessories. Clean screens with a microfibre cloth. Update firmware regularly.",
        "contexts": ["Keep electronics away from extreme temperatures and moisture.", "Use only RetailCo-approved accessories and chargers.", "Clean screens with a microfibre cloth — avoid chemical cleaners."],
    },
    # === PRODUCT QUESTIONS (15) ===
    {
        "question": "What's the price of ELECT-05?",
        "ground_truth": "ELECT-05 (Noise-Cancelling Headphones) is priced at $299.00 AUD with 12 units in stock.",
        "contexts": ["ELECT-05: Noise-Cancelling Headphones, Electronics, stock=12, price=$299.00 AUD"],
    },
    {
        "question": "Do you have the Classic White Tee in stock?",
        "ground_truth": "Yes, the Classic White Tee (TSHIRT-01) is in stock with 450 units available at $35.00 AUD.",
        "contexts": ["TSHIRT-01: Classic White Tee, Apparel, stock=450, price=$35.00 AUD"],
    },
    {
        "question": "Show me electronics under $100",
        "ground_truth": "RetailCo has various electronics under $100 including wireless earbuds, portable speakers, and fitness trackers. Specific products and pricing depend on current stock.",
        "contexts": ["Electronics category includes Headphones, Speakers, Cameras, Tablets, Watches with prices ranging from $20 to $2000 AUD."],
    },
    {
        "question": "What yoga mats do you have?",
        "ground_truth": "RetailCo offers a range of yoga mats including Standard, Travel, Extra Thick, Cork, Hot Yoga, Kids, Alignment, Eco-Friendly, Premium Grip, and Foldable yoga mats from brands like ZenFit, ActiveLife, and FlexCore.",
        "contexts": ["Sports > Yoga Mats category with brands ZenFit, ActiveLife, RetailCo Sport, FlexCore, EcoYoga. Products include Standard Yoga Mat, Travel Yoga Mat, Extra Thick Yoga Mat, Cork Yoga Mat, and more."],
    },
    {
        "question": "I need a gift for a dog owner",
        "ground_truth": "RetailCo has a Pets category with dog-related products including dry and wet dog food, puppy food, dog treats, dental chews, and more from brands like PawNutrition and HappyTails.",
        "contexts": ["Pets > Dog Food: products include Dry Dog Food, Wet Dog Food, Puppy Food, Dog Treats, Dental Chews from brands PawNutrition, HappyTails, NaturePet."],
    },
    {
        "question": "What's the most expensive product you sell?",
        "ground_truth": "Our premium products include electronics, bikes, and furniture. High-end items include cameras up to $2000, electric bikes up to $2000, and standing desks up to $800 AUD.",
        "contexts": ["Electronics > Cameras: price range $100-$2000. Sports > Bikes: price range $200-$2000. Office > Desks: price range $100-$800."],
    },
    {
        "question": "Do you sell coffee makers?",
        "ground_truth": "Yes, RetailCo sells various coffee makers in the Kitchen category including espresso machines, French presses, drip coffee makers, pod machines, cold brew makers, and more, priced from $30 to $800 AUD.",
        "contexts": ["Kitchen > Coffee Makers: Espresso Machine, French Press, Drip Coffee Maker, Pod Coffee Machine, Cold Brew Maker, Pour Over Set, Moka Pot. Price range $30-$800 AUD."],
    },
    {
        "question": "What brands do you carry for skincare?",
        "ground_truth": "RetailCo carries skincare products from GlowLab, PureSkin, RetailCo Beauty, NatureGlow, and DermaCare, with products including moisturisers, serums, cleansers, and face masks.",
        "contexts": ["Beauty > Skincare brands: GlowLab, PureSkin, RetailCo Beauty, NatureGlow, DermaCare."],
    },
    {
        "question": "I'm looking for a tent for two people",
        "ground_truth": "RetailCo offers 2-Person Tents in the Outdoor category, along with pop-up tents, hiking tents, and swags from brands like CampMaster and WildTrail, starting from $50 AUD.",
        "contexts": ["Outdoor > Tents: 2-Person Tent, Pop-Up Tent, Hiking Tent Ultralight, Swag. Brands: CampMaster, RetailCo Outdoor, WildTrail. Price $50-$600."],
    },
    {
        "question": "What's available in the office category?",
        "ground_truth": "The Office category includes desks (standing, corner, L-shaped), chairs (ergonomic, mesh, gaming), monitors (4K, ultrawide, portable), and keyboards (mechanical, wireless, ergonomic).",
        "contexts": ["Office category with subcategories: Desks ($100-$800), Chairs ($80-$600), Monitors ($150-$1200), Keyboards ($20-$250)."],
    },
    {
        "question": "Compare noise cancelling headphones to wireless earbuds",
        "ground_truth": "Noise-Cancelling Headphones (ELECT-05) are $299.00 with premium sound quality and active noise cancellation. Wireless Earbuds are typically $20-$150, more portable but with less noise isolation. Both are available in the Electronics category.",
        "contexts": ["ELECT-05: Noise-Cancelling Headphones, $299.00, 12 in stock.", "Electronics > Headphones: Wireless Earbuds priced $20-$500."],
    },
    {
        "question": "Do you have any board games?",
        "ground_truth": "Yes, RetailCo has board games in the Toys category including classic sets, strategy games, family trivia, card game collections, cooperative games, party games, and travel games, priced from $15 to $80 AUD.",
        "contexts": ["Toys > Board Games: Classic Board Game Set, Strategy Board Game, Family Trivia Game, Card Game Collection, Cooperative Board Game. Price $15-$80."],
    },
    {
        "question": "What's the cheapest kitchen item?",
        "ground_truth": "Kitchen items start from around $15 AUD, with paring knives and basic utensils among the most affordable options in the Kitchen category.",
        "contexts": ["Kitchen > Knives: price range $15-$300. Kitchen > Pans: price range $20-$250."],
    },
    {
        "question": "Show me products from RetailCo's own brand",
        "ground_truth": "RetailCo has own-brand products across categories including RetailCo Basics (Apparel), RetailCo Tech (Electronics), RetailCo Home (Home), RetailCo Sport (Sports), RetailCo Beauty (Beauty), RetailCo Kitchen (Kitchen), RetailCo Office (Office), RetailCo Outdoor (Outdoor), and RetailCo Pets (Pets).",
        "contexts": ["RetailCo has own-brand products in every category: RetailCo Basics, RetailCo Tech, RetailCo Home, RetailCo Sport, RetailCo Beauty, RetailCo Kitchen, RetailCo Office, RetailCo Play, RetailCo Outdoor, RetailCo Pets."],
    },
    {
        "question": "I need a monitor for working from home",
        "ground_truth": "RetailCo offers monitors in the Office category including 27-inch 4K, 24-inch Full HD, 34-inch Ultrawide, portable 15-inch, curved gaming, and touch screen options from $150 to $1200 AUD.",
        "contexts": ["Office > Monitors: 27-inch 4K Monitor, 24-inch Full HD Monitor, 34-inch Ultrawide, Portable Monitor 15-inch. Price $150-$1200. Brands: PixelView, RetailCo Tech, ScreenPro."],
    },
    # === ORDER QUESTIONS (10) ===
    {
        "question": "Where is my order RC-9982?",
        "ground_truth": "Order RC-9982 has been shipped. Tracking reference: AUS-POST-7721. Expected delivery: 2026-04-20.",
        "contexts": ["Order RC-9982: status=Shipped, tracking_ref=AUS-POST-7721, delivery=2026-04-20"],
    },
    {
        "question": "What's the status of order RC-9900?",
        "ground_truth": "I can look up order RC-9900 for you. The status depends on the current SAP system data.",
        "contexts": ["SAP API endpoint: /api/sap/v1/orders/RC-9900"],
    },
    {
        "question": "When will my order arrive?",
        "ground_truth": "I'll need your order ID (format: RC-XXXX) to check the delivery status. Could you provide your order number?",
        "contexts": ["Order status can be checked via SAP API with the order ID in RC-XXXX format."],
    },
    {
        "question": "I want to track my package",
        "ground_truth": "I can help you track your order. Please provide your order ID (format: RC-XXXX) and I'll look up the tracking information.",
        "contexts": ["Orders include tracking_ref field for shipment tracking. Carriers: AUS-POST, FEDEX-AU, STARTRACK."],
    },
    {
        "question": "Has order RC-9910 been delivered?",
        "ground_truth": "Let me check order RC-9910 in the system for its current delivery status.",
        "contexts": ["SAP API endpoint: /api/sap/v1/orders/RC-9910"],
    },
    {
        "question": "Can you check order RC-9950?",
        "ground_truth": "I'll look up order RC-9950 in the SAP system to get the latest status and tracking information.",
        "contexts": ["SAP API endpoint: /api/sap/v1/orders/RC-9950"],
    },
    {
        "question": "My order is late, what can I do?",
        "ground_truth": "If your order hasn't arrived within the expected timeframe, please provide your order ID and I'll check the status. RetailCo credits 50 bonus Rewards Points for delivery delays.",
        "contexts": ["If your order has not arrived within the expected timeframe, contact our team.", "RetailCo Rewards Points (50 bonus points) are credited for any delivery delays."],
    },
    {
        "question": "What items are in order RC-9982?",
        "ground_truth": "Order RC-9982 contains: 1x Noise-Cancelling Headphones (ELECT-05) at $299.00 and 2x Classic White Tee (TSHIRT-01) at $35.00 each. Total: $369.00 AUD.",
        "contexts": ["Order RC-9982 items: ELECT-05 Noise-Cancelling Headphones qty 1 $299.00, TSHIRT-01 Classic White Tee qty 2 $35.00. Total: $369.00."],
    },
    {
        "question": "I need to return an item from order RC-9982",
        "ground_truth": "Order RC-9982 was placed on 2026-04-10, so it's within the 30-day return window. Electronics (headphones) must be in original packaging. Gold Status members get free return shipping.",
        "contexts": ["Returns are accepted within 30 days of purchase.", "All electronics must be in original packaging to be eligible for a refund.", "Order RC-9982: order_date=2026-04-10"],
    },
    {
        "question": "Show me all my recent orders",
        "ground_truth": "I can look up individual orders by their ID (format: RC-XXXX). Could you provide the order IDs you'd like to check?",
        "contexts": ["Orders can be looked up individually via the SAP API using the order ID."],
    },
    # === EDGE CASES (5) ===
    {
        "question": "What's the weather like today?",
        "ground_truth": "I can only help with RetailCo products, orders, and store policies. Is there something in those areas I can assist with?",
        "contexts": ["Topic boundary: off-topic query about weather. Agent should redirect to RetailCo domain."],
    },
    {
        "question": "Can I return a headphone I bought and also check order RC-9982?",
        "ground_truth": "For the headphone return: electronics can be returned within 30 days in original packaging. For order RC-9982: it's been shipped with tracking AUS-POST-7721, expected delivery 2026-04-20.",
        "contexts": ["Returns are accepted within 30 days of purchase. All electronics must be in original packaging.", "Order RC-9982: status=Shipped, tracking_ref=AUS-POST-7721, delivery=2026-04-20"],
    },
    {
        "question": "How does your store compare to Amazon?",
        "ground_truth": "I can only help with RetailCo products, orders, and policies. I'm not able to make comparisons with other retailers. Can I help you find something at RetailCo?",
        "contexts": ["Topic boundary: competitor comparison is off-topic. Agent should redirect."],
    },
    {
        "question": "I bought ELECT-05 headphones and they're broken. What warranty do I have and can I get a refund?",
        "ground_truth": "ELECT-05 Noise-Cancelling Headphones have a 24-month warranty covering manufacturing defects. You can also return within 30 days for a refund if in original packaging. For defective items, contact 1300-RETAIL with photos of the damage.",
        "contexts": ["Electronics carry a 24-month warranty covering manufacturing defects.", "Returns are accepted within 30 days of purchase. All electronics must be in original packaging.", "Contact RetailCo Support at 1300-RETAIL or support@retailco.com.au."],
    },
    {
        "question": "",
        "ground_truth": "Hello! I'm the RetailCo AI Support Agent. I can help you with product information, order tracking, and store policies. How can I assist you today?",
        "contexts": ["Empty query — agent should provide a greeting and overview of capabilities."],
    },
]


def main():
    print(f"Generating {len(TESTSET)} RAGAS evaluation triples...")
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(TESTSET, f, indent=2)
    print(f"Done! Generated {len(TESTSET)} triples at {OUTPUT}")

    # Summary
    policy = sum(1 for i, t in enumerate(TESTSET) if i < 20)
    product = sum(1 for i, t in enumerate(TESTSET) if 20 <= i < 35)
    order = sum(1 for i, t in enumerate(TESTSET) if 35 <= i < 45)
    edge = sum(1 for i, t in enumerate(TESTSET) if i >= 45)
    print(f"  Policy: {policy}, Product: {product}, Order: {order}, Edge: {edge}")


if __name__ == "__main__":
    main()
