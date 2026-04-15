"""
Generate 100 realistic RetailCo retail policy PDF documents.

Produces 20 policy categories x 5 variants each = 100 PDFs in data/policies/.
Uses reportlab for PDF generation and faker for text variation.

Usage:
    python data/generate_policies.py
"""

import random
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

fake = Faker("en_AU")
random.seed(42)
Faker.seed(42)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
RETAILCO_BLUE = colors.HexColor("#003366")
RETAILCO_GOLD = colors.HexColor("#C8A951")
RETAILCO_LIGHT_GREY = colors.HexColor("#F2F2F2")

SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "policies"

# 20 categories, 5 variants each = 100 PDFs
CATEGORIES: dict[str, list[str]] = {
    "returns": ["general", "electronics", "clothing", "furniture", "online"],
    "shipping": ["standard", "express", "rural", "bulky_items", "free_shipping"],
    "warranty": ["general", "electronics", "appliances", "extended", "manufacturer"],
    "privacy": ["general", "online", "loyalty_program", "marketing", "data_collection"],
    "price_match": ["general", "online_competitors", "instore", "clearance", "seasonal"],
    "gift_cards": ["general", "digital", "corporate", "promotional", "refund"],
    "loyalty_program": ["general", "gold_tier", "silver_tier", "points_earning", "points_redemption"],
    "store_credit": ["general", "returns", "promotional", "expired_gift_cards", "exchange"],
    "exchange": ["general", "electronics", "clothing", "size_exchange", "defective_items"],
    "layaway": ["general", "holiday", "furniture", "electronics", "payment_schedule"],
    "refund_exceptions": ["general", "sale_items", "perishables", "personalised", "software"],
    "international_shipping": ["general", "new_zealand", "asia_pacific", "customs", "tracking"],
    "damaged_goods": ["general", "transit_damage", "manufacturing_defect", "reporting", "replacement"],
    "customer_service": ["general", "complaints", "escalation", "response_times", "channels"],
    "rewards_program": ["general", "earning_points", "redeeming_points", "partner_offers", "expiry"],
    "payment_methods": ["general", "afterpay", "credit_card", "gift_card_payment", "bank_transfer"],
    "product_care": ["general", "electronics", "clothing", "furniture", "outdoor"],
    "size_guide": ["general", "womens", "mens", "childrens", "footwear"],
    "order_cancellation": ["general", "before_dispatch", "after_dispatch", "subscription", "preorder"],
    "data_protection": ["general", "gdpr_compliance", "breach_notification", "customer_rights", "retention"],
}

CATEGORY_DISPLAY = {
    "returns": "Returns",
    "shipping": "Shipping",
    "warranty": "Warranty",
    "privacy": "Privacy",
    "price_match": "Price Match",
    "gift_cards": "Gift Cards",
    "loyalty_program": "Loyalty Program",
    "store_credit": "Store Credit",
    "exchange": "Exchange",
    "layaway": "Layaway",
    "refund_exceptions": "Refund Exceptions",
    "international_shipping": "International Shipping",
    "damaged_goods": "Damaged Goods",
    "customer_service": "Customer Service",
    "rewards_program": "Rewards Program",
    "payment_methods": "Payment Methods",
    "product_care": "Product Care",
    "size_guide": "Size Guide",
    "order_cancellation": "Order Cancellation",
    "data_protection": "Data Protection",
}


def _variant_display(variant: str) -> str:
    return variant.replace("_", " ").title()


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "PolicyTitle",
            parent=base["Title"],
            fontSize=22,
            textColor=RETAILCO_BLUE,
            spaceAfter=6 * mm,
            alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "PolicySubtitle",
            parent=base["Normal"],
            fontSize=11,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=10 * mm,
        ),
        "heading1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontSize=16,
            textColor=RETAILCO_BLUE,
            spaceBefore=8 * mm,
            spaceAfter=4 * mm,
        ),
        "heading2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontSize=13,
            textColor=RETAILCO_BLUE,
            spaceBefore=5 * mm,
            spaceAfter=3 * mm,
        ),
        "body": ParagraphStyle(
            "PolicyBody",
            parent=base["Normal"],
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=3 * mm,
        ),
        "numbered": ParagraphStyle(
            "PolicyNumbered",
            parent=base["Normal"],
            fontSize=10,
            leading=14,
            leftIndent=12 * mm,
            bulletIndent=6 * mm,
            spaceAfter=2 * mm,
        ),
        "footer": ParagraphStyle(
            "PolicyFooter",
            parent=base["Normal"],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
        ),
    }


STYLES = _build_styles()


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _random_date(start_year: int = 2022, end_year: int = 2025) -> str:
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    d = start + timedelta(days=random.randint(0, (end - start).days))
    return d.strftime("%d %B %Y")


def _random_version() -> str:
    return f"{random.randint(1, 5)}.{random.randint(0, 9)}"


def _money(low: int = 5, high: int = 500) -> str:
    return f"AUD ${random.randint(low, high)}.00"


def _days() -> int:
    return random.choice([3, 5, 7, 10, 14, 21, 28, 30, 45, 60, 90])


def _retailco_term() -> str:
    return random.choice([
        "RetailCo Rewards Points",
        "Gold Status",
        "Silver Status",
        "RetailCo Rewards Points",
        "RetailCo Store Credit",
        "RetailCo Gift Card",
    ])


def _aus_state() -> str:
    return random.choice(["NSW", "VIC", "QLD", "WA", "SA", "TAS", "NT", "ACT"])


def _aus_city() -> str:
    return random.choice([
        "Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide",
        "Hobart", "Darwin", "Canberra", "Gold Coast", "Newcastle",
    ])


# ---------------------------------------------------------------------------
# Header table
# ---------------------------------------------------------------------------

def _header_table(version: str, effective_date: str) -> Table:
    logo_text = Paragraph(
        '<font size="18" color="#003366"><b>RetailCo</b></font>'
        '&nbsp;&nbsp;<font size="10" color="#C8A951">Policy Document</font>',
        STYLES["body"],
    )
    meta = Paragraph(
        f'<font size="9" color="#666666">Version {version} &bull; '
        f'Effective {effective_date}</font>',
        ParagraphStyle("meta", parent=STYLES["body"], alignment=TA_LEFT, fontSize=9),
    )
    t = Table([[logo_text, meta]], colWidths=[10 * cm, 7 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, RETAILCO_BLUE),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 4 * mm),
    ]))
    return t


# ---------------------------------------------------------------------------
# Content generators
# ---------------------------------------------------------------------------

def _gen_paragraph(sentences: int = 3, category: str = "", variant: str = "") -> str:
    """Generate a paragraph with RetailCo flavour and faker variation."""
    parts: list[str] = []
    for _ in range(sentences):
        r = random.random()
        if r < 0.10:
            parts.append(
                f"Customers holding {_retailco_term()} are entitled to "
                f"additional benefits as outlined in this section."
            )
        elif r < 0.18:
            parts.append(
                f"RetailCo reserves the right to modify this policy with "
                f"{_days()} days written notice to affected customers."
            )
        elif r < 0.26:
            parts.append(
                f"Items valued over {_money(50, 500)} may require additional "
                f"verification at the point of sale or upon return."
            )
        elif r < 0.34:
            parts.append(
                f"This policy applies to all RetailCo stores across Australia, "
                f"including locations in {_aus_city()} and {_aus_city()}."
            )
        elif r < 0.42:
            parts.append(
                f"Gold Status members enjoy priority processing and dedicated "
                f"support via the RetailCo Concierge line (1300-GOLD-RC)."
            )
        elif r < 0.50:
            parts.append(
                f"Silver Status members receive {random.randint(5, 15)}% bonus "
                f"RetailCo Rewards Points on qualifying purchases in this category."
            )
        elif r < 0.58:
            parts.append(
                f"All monetary values in this document are expressed in Australian "
                f"Dollars (AUD) and are inclusive of GST where applicable."
            )
        elif r < 0.66:
            parts.append(
                f"RetailCo partners with Australia Post and StarTrack for domestic "
                f"deliveries across metropolitan, regional, and remote {_aus_state()} areas."
            )
        elif r < 0.74:
            parts.append(
                f"For enquiries related to this policy, contact RetailCo Customer "
                f"Service at 1300-RETAIL or email support@retailco.com.au."
            )
        elif r < 0.82:
            parts.append(
                f"This policy has been prepared in accordance with the Australian "
                f"Consumer Law and the Competition and Consumer Act 2010 (Cth)."
            )
        else:
            parts.append(fake.sentence(nb_words=random.randint(12, 22)))
    return " ".join(parts)


def _gen_numbered_items(count: int = 5) -> list[str]:
    """Return a list of numbered policy items."""
    pool = [
        "The customer must present a valid receipt or proof of purchase dated within the applicable period.",
        f"Refunds will be processed to the original payment method within {_days()} business days.",
        "Items must be in their original packaging with all tags and accessories included.",
        f"Gold Status members are exempt from restocking fees on items valued under {_money(100, 300)}.",
        f"Silver Status members earn double RetailCo Rewards Points during promotional periods.",
        f"Gift cards and store credit vouchers are non-refundable and expire {_days()} days after issue.",
        f"Delivery to regional and remote areas in {_aus_state()} may attract an additional surcharge of {_money(5, 25)}.",
        f"Exchanges must be completed within {_days()} days of the original purchase.",
        "Customers may lodge a complaint via the RetailCo Customer Service Portal or by calling 1300-RETAIL.",
        "RetailCo Rewards Points earned on returned items will be deducted from the member's balance.",
        "All prices displayed are in Australian Dollars (AUD) and are inclusive of GST.",
        f"Orders exceeding {_money(200, 1000)} qualify for free standard shipping to metro areas.",
        "Personalised or custom-made items are excluded from the standard return policy.",
        "Warranty claims must be accompanied by the original tax invoice and product serial number.",
        "RetailCo partners with Australia Post and StarTrack for all domestic deliveries.",
        f"Processing may take up to {random.randint(2, 10)} business days during peak periods such as Boxing Day sales.",
        f"Customers in {_aus_state()} and {_aus_state()} should allow additional transit time for deliveries.",
        f"A valid Australian photo ID may be required for transactions exceeding {_money(500, 2000)}.",
        "RetailCo Rewards Points are non-transferable between member accounts unless otherwise specified.",
        f"Gold Status members receive complimentary {fake.word()} services at select RetailCo locations.",
    ]
    selected = random.sample(pool, min(count, len(pool)))
    return [f"{i}. {text}" for i, text in enumerate(selected, 1)]


SUBSECTION_TITLES = [
    "Eligibility Criteria", "Process Overview", "Timeframes and Deadlines",
    "Exceptions and Exclusions", "Customer Responsibilities",
    "RetailCo Obligations", "Dispute Resolution", "Contact Information",
    "Escalation Procedure", "Record Keeping Requirements",
    "Quality Assurance Standards", "Compliance Requirements",
    "Special Conditions for Online Purchases", "In-Store Procedures",
    "Gold Status Member Benefits", "Silver Status Member Benefits",
    "RetailCo Rewards Points Integration", "Australian Consumer Law Compliance",
    "Privacy and Data Handling", "Documentation Requirements",
    "Verification and Approval Process", "Refund Calculation Method",
    "Regional Considerations", "Seasonal Adjustments",
    "Staff Training Requirements", "Audit and Review Schedule",
]


# ---------------------------------------------------------------------------
# Category-specific intro text
# ---------------------------------------------------------------------------

CATEGORY_INTROS: dict[str, str] = {
    "returns": (
        "RetailCo is committed to ensuring customer satisfaction with every purchase. "
        "This Returns Policy outlines the conditions under which products may be returned "
        "to any RetailCo store or via our online returns portal. All returns are subject "
        "to the Australian Consumer Law and RetailCo's internal guidelines. RetailCo Rewards "
        "members may be entitled to enhanced return conditions based on their membership tier."
    ),
    "shipping": (
        "RetailCo partners with leading Australian carriers to deliver your orders "
        "safely and on time. This Shipping Policy covers standard, express, and "
        "specialised delivery options across metropolitan, regional, and rural Australia. "
        "Shipping costs are calculated in AUD at checkout and may vary based on destination, "
        "weight, and the customer's RetailCo Rewards membership tier."
    ),
    "warranty": (
        "RetailCo stands behind the quality of every product sold. This Warranty Policy "
        "details the coverage, claims process, and remedies available under both "
        "manufacturer warranties and RetailCo's extended warranty program. Gold Status "
        "members receive priority warranty processing."
    ),
    "privacy": (
        "RetailCo Pty Ltd respects your privacy and is committed to protecting your "
        "personal information in accordance with the Australian Privacy Act 1988 and "
        "the Australian Privacy Principles (APPs). This policy explains how we collect, "
        "use, store, and disclose your personal data across all RetailCo channels."
    ),
    "price_match": (
        "RetailCo's Price Match Guarantee ensures you always get the best value. "
        "If you find an identical product at a lower price from an eligible Australian "
        "retailer, we will match that price. Gold Status members receive an additional "
        "5% discount on the matched price, credited as RetailCo Rewards Points."
    ),
    "gift_cards": (
        "RetailCo Gift Cards are a convenient gifting option redeemable at all "
        "RetailCo stores and online at retailco.com.au. This policy covers the terms "
        "of purchase, usage, expiry, and balance enquiries for both physical and digital "
        "gift cards, denominated in Australian Dollars (AUD)."
    ),
    "loyalty_program": (
        "The RetailCo Loyalty Program rewards our valued customers with RetailCo Rewards "
        "Points on every purchase. Members progress through Silver Status and Gold Status "
        "tiers, unlocking exclusive benefits, early access to sales, and bonus earning rates."
    ),
    "store_credit": (
        "RetailCo Store Credit provides a flexible alternative to cash refunds. "
        "Store credit is issued as a digital or physical RetailCo credit voucher and "
        "can be used for purchases across all RetailCo stores and online, denominated in AUD."
    ),
    "exchange": (
        "RetailCo's Exchange Policy allows customers to swap eligible products "
        "for alternative sizes, colours, or models. Exchanges are processed in-store "
        "or via our online portal at retailco.com.au/exchange, subject to stock availability."
    ),
    "layaway": (
        "RetailCo's Layaway Program allows customers to reserve products and pay "
        "in instalments over an agreed period. This policy outlines eligibility, "
        "payment schedules, cancellation terms, and the treatment of RetailCo "
        "Rewards Points earned on layaway purchases."
    ),
    "refund_exceptions": (
        "While RetailCo offers a generous returns policy, certain categories of "
        "products are excluded from standard refund eligibility. This policy "
        "details these exceptions in compliance with Australian Consumer Law "
        "and RetailCo's quality assurance standards."
    ),
    "international_shipping": (
        "RetailCo ships to select international destinations from our Australian "
        "distribution centres in Sydney and Melbourne. This policy covers available "
        "destinations, shipping methods, customs and duties obligations, and delivery "
        "timeframes. All prices are quoted in AUD."
    ),
    "damaged_goods": (
        "If you receive a damaged product from RetailCo, we want to make it right. "
        "This policy outlines the process for reporting damage, obtaining a replacement "
        "or refund, and the roles of RetailCo, our carrier partners, and the customer "
        "in resolving damaged goods claims."
    ),
    "customer_service": (
        "RetailCo is dedicated to providing outstanding customer service across all "
        "channels. This policy sets out our service standards, response timeframes, "
        "complaint handling procedures, and escalation pathways. Gold Status members "
        "enjoy dedicated priority support."
    ),
    "rewards_program": (
        "The RetailCo Rewards Program lets you earn RetailCo Rewards Points on every "
        "eligible purchase. Points can be redeemed for discounts, gift cards, and "
        "exclusive experiences. Gold Status and Silver Status members enjoy "
        "accelerated earning rates and exclusive partner offers."
    ),
    "payment_methods": (
        "RetailCo accepts a wide range of payment methods to make your shopping "
        "experience convenient. This policy outlines accepted payment types, "
        "instalment options including Afterpay and Zip, and any applicable surcharges. "
        "All transactions are processed in Australian Dollars (AUD)."
    ),
    "product_care": (
        "Proper care extends the life of your RetailCo purchases. This guide "
        "provides care instructions, cleaning recommendations, and storage tips "
        "for common product categories sold at RetailCo stores across Australia."
    ),
    "size_guide": (
        "RetailCo's Size Guide helps you find the perfect fit. Measurements are "
        "provided in Australian standard sizing. Gold Status members can access "
        "complimentary fitting consultations at select RetailCo stores."
    ),
    "order_cancellation": (
        "RetailCo allows customers to cancel orders under certain conditions. "
        "This policy covers cancellation windows, refund processing times, and "
        "the impact on RetailCo Rewards Points already earned on the order."
    ),
    "data_protection": (
        "RetailCo takes the protection of customer data seriously. This policy "
        "outlines our obligations under the Privacy Act 1988, the Notifiable Data "
        "Breaches scheme, and our internal data governance framework. All customer "
        "data is stored on servers located within Australia."
    ),
}

# Section titles pool per category
CATEGORY_SECTIONS: dict[str, list[str]] = {
    "returns": [
        "General Return Conditions",
        "Online Returns Process",
        "In-Store Returns Process",
        "Refund Methods and Timeframes",
        "RetailCo Rewards Points on Returns",
        "Consumer Guarantees under Australian Consumer Law",
        "Non-Returnable Items",
        "Condition Requirements for Returns",
        "Return Shipping Arrangements",
    ],
    "shipping": [
        "Standard Shipping Rates and Timeframes",
        "Express Delivery Options",
        "Regional and Remote Area Delivery",
        "Delivery Partners and Tracking",
        "Click and Collect Service",
        "Authority to Leave and Signature Requirements",
        "Shipping Cost Calculations",
        "Delivery Failure and Redelivery",
        "Shipping for RetailCo Rewards Members",
    ],
    "warranty": [
        "Standard Warranty Coverage",
        "Extended Warranty Options",
        "Warranty Claims Process",
        "Exclusions and Limitations",
        "Repair, Replacement, and Refund Remedies",
        "Warranty for Gold Status Members",
        "Australian Consumer Guarantee Rights",
        "Commercial and Bulk Purchase Warranties",
    ],
    "privacy": [
        "Information We Collect",
        "How We Use Your Information",
        "Data Security Measures",
        "Your Rights Under the Privacy Act",
        "Third-Party Disclosure",
        "Marketing and Communication Preferences",
        "Cookies and Online Tracking",
        "Data Retention and Deletion",
    ],
    "price_match": [
        "Price Match Eligibility",
        "How to Request a Price Match",
        "Excluded Products and Retailers",
        "Price Match for Online Purchases",
        "RetailCo Rewards Benefits on Price Matches",
        "Seasonal and Clearance Pricing",
        "Verification Process",
    ],
    "gift_cards": [
        "Gift Card Purchase Options",
        "Terms and Conditions of Use",
        "Expiry and Balance Enquiries",
        "Lost or Stolen Gift Cards",
        "Corporate and Bulk Gift Cards",
        "Digital Gift Card Delivery",
        "Gift Card Refund Conditions",
    ],
    "loyalty_program": [
        "Program Overview and Enrolment",
        "Membership Tiers and Qualification",
        "Gold Status Benefits and Privileges",
        "Silver Status Benefits and Privileges",
        "Points Earning Structure",
        "Points Redemption Options",
        "Tier Maintenance and Review",
        "Program Terms and Conditions",
    ],
    "store_credit": [
        "Issuance of Store Credit",
        "Redemption Terms",
        "Expiry and Extensions",
        "Store Credit for Returns Without Receipt",
        "Transfer and Gifting of Store Credit",
        "Corporate Store Credit Accounts",
        "Dispute Resolution for Store Credit",
    ],
    "exchange": [
        "Exchange Eligibility and Timeframes",
        "Size and Colour Exchanges",
        "Product Upgrade and Downgrade Exchanges",
        "Exchange for Defective Items",
        "Online Exchange Process",
        "In-Store Exchange Procedures",
        "Exchanges for RetailCo Rewards Members",
    ],
    "layaway": [
        "Layaway Eligibility and Minimum Purchase",
        "Deposit and Payment Schedule",
        "Cancellation and Forfeit Conditions",
        "Item Storage and Release",
        "Holiday Layaway Specials",
        "Layaway for Gold Status Members",
        "Integration with RetailCo Rewards Points",
    ],
    "refund_exceptions": [
        "Sale and Clearance Item Exclusions",
        "Perishable and Hygiene Products",
        "Personalised and Custom-Made Items",
        "Digital Products and Software",
        "Subscription and Service Exclusions",
        "Australian Consumer Law Overrides",
        "Exception Dispute Resolution",
    ],
    "international_shipping": [
        "Available Destinations and Rates",
        "New Zealand Shipping Options",
        "Asia-Pacific Shipping Options",
        "Customs Duties and Import Taxes",
        "International Tracking and Delivery Times",
        "Returns on International Orders",
        "Prohibited and Restricted Items",
    ],
    "damaged_goods": [
        "Reporting Damaged Goods",
        "Transit Damage Claims Process",
        "Manufacturing Defect Resolution",
        "Photographic Evidence Requirements",
        "Replacement and Refund Options",
        "Gold Status Priority Handling",
        "Carrier Liability and Insurance",
    ],
    "customer_service": [
        "Contact Channels and Operating Hours",
        "Service Level Commitments",
        "Complaints Handling Procedure",
        "Escalation Pathways",
        "Customer Feedback and Surveys",
        "Accessibility and Inclusion",
        "Gold Status Concierge Service",
    ],
    "rewards_program": [
        "Earning RetailCo Rewards Points",
        "Redeeming Points for Rewards",
        "Partner Offers and Conversions",
        "Points Expiry and Account Maintenance",
        "Special Earning Promotions",
        "Birthday and Referral Bonuses",
        "Rewards Program Terms and Conditions",
    ],
    "payment_methods": [
        "Accepted Payment Methods",
        "Afterpay Terms and Conditions",
        "Credit and Debit Card Processing",
        "Gift Card and Store Credit Payments",
        "Bank Transfer and Direct Debit",
        "Payment Security and Fraud Prevention",
        "Surcharges and Currency",
    ],
    "product_care": [
        "Electronics Care and Maintenance",
        "Clothing and Fabric Care",
        "Furniture Care and Assembly",
        "Outdoor and Sporting Goods Care",
        "Warranty Implications of Improper Care",
        "Recommended Cleaning Products",
        "Storage and Seasonal Care Tips",
    ],
    "size_guide": [
        "How to Measure Yourself",
        "Australian Standard Sizing Charts",
        "Brand-Specific Sizing Variations",
        "Online Fit Recommendation Tools",
        "Returns and Exchanges for Sizing Issues",
        "In-Store Fitting Services",
        "Adaptive and Inclusive Sizing",
    ],
    "order_cancellation": [
        "Cancellation Window and Eligibility",
        "Cancellation Before Dispatch",
        "Cancellation After Dispatch",
        "Subscription Order Cancellation",
        "Pre-Order Cancellation",
        "Refund Processing for Cancelled Orders",
        "Impact on RetailCo Rewards Points",
    ],
    "data_protection": [
        "Data Protection Principles",
        "Lawful Basis for Processing",
        "Data Breach Notification Procedures",
        "Customer Rights and Access Requests",
        "Data Retention Schedule",
        "Cross-Border Data Transfers",
        "Data Protection Officer Contact",
    ],
}

# Category-specific extra detail paragraphs to sprinkle in
CATEGORY_DETAIL_POOLS: dict[str, list[str]] = {
    "returns": [
        "All returned items are inspected by the RetailCo Returns Centre in {city} before a refund is processed. Items that do not meet the return condition requirements will be returned to the customer at their expense.",
        "For online returns, customers can generate a prepaid return label through their RetailCo account. Gold Status members receive free return shipping on all items regardless of the reason for return.",
        "Seasonal items such as Christmas decorations and Easter products must be returned within 14 days of purchase and before the relevant holiday date.",
        "RetailCo reserves the right to refuse returns where there is evidence of misuse, wear and tear beyond normal use, or where the item has been altered or modified.",
        "In cases where a refund is due, the credit will appear on the customer's statement within 5-10 business days depending on the financial institution.",
    ],
    "shipping": [
        "RetailCo's distribution centres are located in {city} and {city}, enabling efficient dispatch to all states and territories across Australia.",
        "Bulky items such as furniture, large appliances, and outdoor equipment may attract a surcharge of {money} for delivery to the customer's door.",
        "Gold Status members are entitled to free express shipping on all orders, saving up to {money} per order compared to standard members.",
        "Customers in remote areas of {state} and {state} should allow an additional 5-10 business days for delivery due to carrier limitations.",
        "Same-day delivery is available in select metro areas of Sydney and Melbourne for orders placed before 12:00 PM AEST.",
    ],
    "warranty": [
        "RetailCo's Extended Care warranty is underwritten by a licensed Australian insurance provider and covers accidental damage not included in the standard manufacturer warranty.",
        "Warranty repairs are carried out by RetailCo's authorised service partners across Australia. Customers in {city} and {city} have access to in-store repair facilities.",
        "For products under {money} in value, RetailCo may offer a direct replacement rather than a repair to minimise customer inconvenience.",
        "Gold Status members receive complimentary loan devices during the warranty repair period for eligible electronics and appliances.",
        "Australian Consumer Law guarantees apply independently of any warranty offered by RetailCo or the manufacturer. Nothing in this policy limits your rights under the law.",
    ],
    "privacy": [
        "RetailCo's data centres are located in {city} and {city}, ensuring all customer data remains within Australian jurisdiction at all times.",
        "We engage independent security auditors to conduct annual penetration testing and vulnerability assessments of our systems.",
        "RetailCo Rewards member data, including purchase history and preference information, is encrypted at rest using AES-256 encryption.",
        "In the event of a data breach that is likely to result in serious harm, RetailCo will notify affected individuals and the Office of the Australian Information Commissioner within 72 hours.",
        "Customers may request a complete copy of their personal data held by RetailCo by contacting our Privacy Officer at privacy@retailco.com.au.",
    ],
    "price_match": [
        "Price match requests can be submitted in-store, online via the RetailCo Price Match form, or by contacting Customer Service at 1300-RETAIL.",
        "The competing retailer must be an established Australian business with a physical or online presence accessible to the general public.",
        "Gold Status members receive the matched price plus an additional 5% discount, which is credited as RetailCo Rewards Points within 48 hours.",
        "Price matching does not apply during promotional events where RetailCo's price is already reduced below the competitor's price.",
        "RetailCo staff will verify the competitor's price at the time of the request. Screenshot evidence may be required for online price matches.",
    ],
    "gift_cards": [
        "RetailCo Gift Cards comply with the Treasury Laws Amendment (Gift Cards) Act 2018, which mandates a minimum three-year expiry period.",
        "Corporate customers can order personalised branded gift cards in bulk with a minimum order of 50 units. Contact corporate@retailco.com.au for pricing.",
        "Digital gift cards are delivered instantly via email and can be added to Apple Wallet, Google Pay, or the RetailCo app for contactless use.",
        "Lost physical gift cards can be replaced if the customer provides the original receipt and a statutory declaration. A replacement fee of {money} applies.",
        "Gift card balances can be checked online at retailco.com.au/giftcard, via the RetailCo app, or by calling 1300-RETAIL.",
    ],
    "loyalty_program": [
        "The RetailCo Loyalty Program is free to join and is open to all Australian residents aged 16 years and over.",
        "Gold Status requires a minimum annual spend of AUD $2,000 across all RetailCo channels. Benefits include 2x points earning, free shipping, and priority customer service.",
        "Silver Status requires a minimum annual spend of AUD $500. Benefits include 1.5x points earning, free gift wrapping, and early access to mid-season sales.",
        "Tier status is assessed annually on the anniversary of the member's enrolment date. Tier downgrades take effect 30 days after the assessment date.",
        "RetailCo Rewards Points are earned on the purchase price excluding delivery fees and gift card purchases. Points are credited within 48 hours of purchase.",
    ],
    "store_credit": [
        "Store credit is issued at the current selling price of the returned item if no receipt is presented. This may differ from the original purchase price.",
        "Store credit vouchers (physical or digital) are valid for 36 months from the date of issue, in compliance with Australian consumer regulations.",
        "RetailCo Store Credit can be used in combination with other payment methods including cash, card, Afterpay, and gift cards.",
        "Corporate store credit accounts are available for approved business customers. Contact your RetailCo Business Account Manager for details.",
        "Expired store credit can be reactivated within 6 months of expiry by contacting Customer Service. A reactivation fee of {money} may apply.",
    ],
    "exchange": [
        "Size and colour exchanges are processed at no additional cost provided the replacement item is the same price. Price differences are charged or credited accordingly.",
        "Online exchanges can be initiated through the customer's RetailCo account. A prepaid shipping label is provided for Gold and Silver Status members.",
        "In-store exchanges are processed immediately at any RetailCo location across Australia, subject to stock availability at that store.",
        "If the desired exchange item is not available in-store, RetailCo staff can order it from another location with delivery within {days} business days.",
        "Exchanges for defective items are not subject to the standard exchange timeframe and can be processed at any time within the warranty period.",
    ],
    "layaway": [
        "The minimum layaway purchase amount is AUD $100. A non-refundable deposit of 20% is required at the time of placing the item on layaway.",
        "Layaway payments can be made in-store, online, or by setting up automatic direct debit from an Australian bank account.",
        "If the layaway balance is not paid within 90 days, the item is returned to stock and the deposit is forfeited unless exceptional circumstances apply.",
        "Gold Status members enjoy extended layaway terms of up to 120 days and a reduced deposit of 10% on qualifying items.",
        "RetailCo Rewards Points are earned on layaway items at the time of final payment and item collection, not at the time of deposit.",
    ],
    "refund_exceptions": [
        "Items marked as 'Final Sale' at the time of purchase are clearly labelled both in-store and online. These items are not eligible for refund or exchange.",
        "Perishable goods including food, flowers, and plants cannot be returned for a refund but may be exchanged if defective.",
        "Personalised items bearing the customer's name, initials, or custom specifications are non-refundable unless they arrive defective or not as ordered.",
        "Opened software, video games, and digital media are non-refundable due to licensing restrictions unless the product is faulty.",
        "Nothing in this exceptions policy limits the customer's rights under the Australian Consumer Law where a product is defective, not fit for purpose, or not as described.",
    ],
    "international_shipping": [
        "RetailCo ships to New Zealand, Singapore, Hong Kong, Japan, the United Kingdom, and the United States from our Australian fulfilment centres.",
        "New Zealand customers benefit from the closest proximity to our {city} distribution centre, with standard delivery in 5-10 business days.",
        "Customs duties and import taxes are the responsibility of the recipient. These are determined by the destination country's customs authority.",
        "RetailCo provides full customs documentation including a commercial invoice and harmonised system (HS) codes with every international shipment.",
        "International returns must be shipped back to RetailCo's Australian returns centre at the customer's expense unless the item is defective.",
    ],
    "damaged_goods": [
        "Transit damage should be reported within 48 hours of delivery. Photographic evidence of the packaging and the damaged item is required.",
        "RetailCo will arrange a replacement or full refund for any item confirmed as damaged in transit, at no cost to the customer.",
        "Manufacturing defects discovered within the warranty period are covered regardless of when they are reported, subject to verification by RetailCo's quality team.",
        "Gold Status members receive priority handling for damaged goods claims, with resolution targeted within 24 hours of reporting.",
        "Where an item is confirmed as having a manufacturing defect, RetailCo will also reimburse reasonable return shipping costs incurred by the customer.",
    ],
    "customer_service": [
        "RetailCo's Customer Service team is available Monday to Friday 8:00 AM to 8:00 PM AEST, and Saturday 9:00 AM to 5:00 PM AEST.",
        "Gold Status members have access to a dedicated Concierge line with extended hours and priority queue placement.",
        "Formal complaints are acknowledged within 2 business days and resolved within 10 business days. Complex complaints may take up to 21 business days.",
        "Customers who are not satisfied with the resolution of their complaint may escalate to the RetailCo Customer Advocate or the relevant state consumer affairs body.",
        "RetailCo conducts regular customer satisfaction surveys and publishes an annual Customer Service Report detailing performance against our service commitments.",
    ],
    "rewards_program": [
        "RetailCo Rewards Points are earned at a rate of 1 point per AUD $1 spent for standard members, 1.5 points for Silver Status, and 2 points for Gold Status.",
        "Points can be redeemed at checkout at a rate of 100 points = AUD $1.00 discount. The minimum redemption is 500 points (AUD $5.00).",
        "RetailCo has partnered with Qantas Frequent Flyer and Velocity Frequent Flyer for points conversions at a ratio of 4 RetailCo Points to 1 airline point.",
        "RetailCo Rewards Points expire 24 months after the date they were earned. Members are notified 30 days before points expire.",
        "Birthday Bonus: Members receive 500 bonus RetailCo Rewards Points in their birthday month, automatically credited to their account.",
    ],
    "payment_methods": [
        "RetailCo accepts Visa, Mastercard, and American Express credit and debit cards both in-store and online. A {surcharge}% surcharge applies to American Express.",
        "Afterpay is available for purchases between AUD $50 and AUD $1,500, split into 4 fortnightly interest-free payments.",
        "Zip Pay and Zip Money are available for flexible payment plans on purchases up to AUD $5,000 with weekly or monthly repayment options.",
        "Apple Pay, Google Pay, and Samsung Pay are accepted at all RetailCo stores with contactless-enabled terminals.",
        "Bank transfer payments for online orders must be received within 3 business days. Orders are not dispatched until payment is confirmed.",
    ],
    "product_care": [
        "Always refer to the manufacturer's care label and instructions included with your product for specific guidance.",
        "Electronics should be kept in a cool, dry environment away from direct sunlight and extreme temperatures.",
        "Clothing made from natural fibres such as cotton, linen, and wool should be washed on a gentle cycle with cold water to prevent shrinkage.",
        "Furniture care includes regular dusting, avoiding direct sunlight to prevent fading, and using coasters to protect surfaces from heat and moisture.",
        "Outdoor equipment should be cleaned after each use, stored in a dry location, and inspected for wear before each subsequent use.",
    ],
    "size_guide": [
        "RetailCo uses Australian standard sizing based on body measurements in centimetres. International size conversions are provided on each product page.",
        "We recommend measuring yourself with a flexible tape measure while wearing light clothing. Take chest, waist, hip, and inseam measurements.",
        "Sizes may vary slightly between brands and product lines. Check the specific size chart on the product page for the most accurate fit information.",
        "Gold Status members can book a free personal fitting appointment at select RetailCo stores in {city}, {city}, and {city}.",
        "If you are between sizes, we recommend ordering the larger size. RetailCo offers free size exchanges for all clothing purchases.",
    ],
    "order_cancellation": [
        "Online orders can be cancelled within 1 hour of placement by logging into your RetailCo account and selecting 'Cancel Order'.",
        "Once an order enters the dispatch process, it cannot be cancelled. The customer may instead return the item after delivery under the Returns Policy.",
        "Pre-orders can be cancelled at any time before the product ships. The full pre-order amount will be refunded within 5 business days.",
        "Subscription orders can be cancelled before the next billing date via your RetailCo account or by contacting Customer Service.",
        "RetailCo Rewards Points earned on cancelled orders are automatically reversed within 48 hours of the cancellation being processed.",
    ],
    "data_protection": [
        "RetailCo processes personal data under the lawful bases of contract performance, legal obligation, legitimate interest, and consent as applicable.",
        "In the event of a notifiable data breach, RetailCo will comply with the Notifiable Data Breaches (NDB) scheme under Part IIIC of the Privacy Act 1988.",
        "Customers have the right to access, correct, and request deletion of their personal data. Requests can be submitted to privacy@retailco.com.au.",
        "RetailCo retains transaction records for a minimum of 7 years in compliance with Australian tax law. Marketing consent records are retained for the life of the account.",
        "RetailCo does not transfer personal data outside of Australia unless the overseas recipient is subject to equivalent privacy protections.",
    ],
}


# ---------------------------------------------------------------------------
# Build a section with subsections and numbered items
# ---------------------------------------------------------------------------

def _build_section(
    elements: list,
    section_num: int,
    title: str,
    category: str,
    variant: str,
    available_subsections: list[str],
) -> None:
    """Append a full section (heading + body + subsections + numbered items)."""
    elements.append(Paragraph(f"{section_num}. {title}", STYLES["heading1"]))

    # Section intro paragraph
    elements.append(Paragraph(
        _gen_paragraph(random.randint(3, 5), category, variant), STYLES["body"]
    ))

    # Optionally include a category-specific detail paragraph
    detail_pool = CATEGORY_DETAIL_POOLS.get(category, [])
    if detail_pool and random.random() < 0.6:
        detail = random.choice(detail_pool)
        detail = detail.format(
            city=_aus_city(),
            state=_aus_state(),
            money=_money(10, 100),
            days=_days(),
            surcharge=random.choice(["1.0", "1.5", "2.0"]),
        )
        elements.append(Paragraph(detail, STYLES["body"]))

    # Subsections
    num_subsections = random.randint(1, 3)
    chosen_subs = random.sample(available_subsections, min(num_subsections, len(available_subsections)))
    for sub_idx, sub_title in enumerate(chosen_subs, 1):
        elements.append(
            Paragraph(f"{section_num}.{sub_idx} {sub_title}", STYLES["heading2"])
        )
        elements.append(Paragraph(
            _gen_paragraph(random.randint(2, 4), category, variant), STYLES["body"]
        ))

        # Numbered list
        if random.random() < 0.75:
            for item_text in _gen_numbered_items(random.randint(3, 6)):
                elements.append(Paragraph(item_text, STYLES["numbered"]))
            elements.append(Spacer(1, 3 * mm))

        # Additional body paragraph
        if random.random() < 0.5:
            elements.append(Paragraph(
                _gen_paragraph(random.randint(2, 3), category, variant), STYLES["body"]
            ))


# ---------------------------------------------------------------------------
# Mandatory Returns content
# ---------------------------------------------------------------------------

MANDATORY_RETURNS_TEXT = (
    "Returns are accepted within 30 days of purchase. Gold Status members receive "
    "free return shipping on all items. All electronics must be in original packaging "
    "to be eligible for a refund."
)

RETURNS_CHECKLIST = [
    "1. The item must be returned within 30 days of the original purchase date.",
    "2. A valid receipt, tax invoice, or RetailCo order confirmation email must be presented.",
    "3. The item must be in its original condition, unused, and with all tags attached.",
    "4. Electronics must be returned in their original packaging with all accessories.",
    "5. Gold Status members receive free return shipping on all items regardless of value.",
    "6. Silver Status members receive a 15-day extension to the standard 30-day return window.",
    "7. Refunds are processed to the original payment method within 5-10 business days.",
    "8. RetailCo Rewards Points earned on the original purchase will be deducted upon return.",
]


# ---------------------------------------------------------------------------
# Document control table
# ---------------------------------------------------------------------------

def _document_control_table(
    full_title: str, version: str, effective_date: str, category: str
) -> Table:
    cat_display = CATEGORY_DISPLAY.get(category, category.replace("_", " ").title())
    data = [
        ["Document Title", full_title],
        ["Version", version],
        ["Effective Date", effective_date],
        ["Next Review Date", _random_date(2025, 2026)],
        ["Document Owner", f"RetailCo {cat_display} Department"],
        ["Approved By", fake.name()],
        ["Classification", random.choice(["Internal", "Public", "Confidential"])],
        ["ABN", "12 345 678 901"],
    ]
    t = Table(data, colWidths=[6 * cm, 11 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), RETAILCO_LIGHT_GREY),
        ("TEXTCOLOR", (0, 0), (0, -1), RETAILCO_BLUE),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
        ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
    ]))
    return t


# ---------------------------------------------------------------------------
# Generate a single policy PDF
# ---------------------------------------------------------------------------

def generate_policy_pdf(category: str, variant: str, output_dir: Path) -> Path:
    """Generate a single policy PDF with 2-5 pages of content."""
    filename = f"{category}_{variant}_policy.pdf"
    filepath = output_dir / filename

    cat_display = CATEGORY_DISPLAY.get(category, category.replace("_", " ").title())
    var_display = _variant_display(variant)
    full_title = f"{cat_display} Policy \u2014 {var_display}"

    version = _random_version()
    effective_date = _random_date()

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        title=full_title,
        author="RetailCo Pty Ltd",
    )

    elements: list = []

    # ---- Page 1: Header + title + intro ----
    elements.append(_header_table(version, effective_date))
    elements.append(Spacer(1, 8 * mm))
    elements.append(Paragraph(full_title, STYLES["title"]))
    elements.append(Paragraph(
        f"Version {version} &bull; Effective {effective_date} &bull; "
        f"RetailCo Pty Ltd (ABN 12 345 678 901)",
        STYLES["subtitle"],
    ))

    # Scope / overview
    elements.append(Paragraph("Document Overview", STYLES["heading1"]))
    intro = CATEGORY_INTROS.get(category, _gen_paragraph(4, category, variant))
    elements.append(Paragraph(intro, STYLES["body"]))
    elements.append(Paragraph(
        _gen_paragraph(random.randint(2, 4), category, variant), STYLES["body"]
    ))
    elements.append(Paragraph(
        f"This document applies to the <b>{var_display}</b> sub-category and should be "
        f"read in conjunction with RetailCo's overarching {cat_display} framework. "
        f"Where this policy conflicts with the Australian Consumer Law, the law prevails.",
        STYLES["body"],
    ))

    # ---- Build sections ----
    section_pool = CATEGORY_SECTIONS.get(category, [
        "Scope and Applicability", "Key Definitions", "Procedures and Process",
        "Rights and Obligations", "Exceptions and Special Cases",
        "Compliance and Review", "Contact and Support",
    ])
    subsection_pool = list(SUBSECTION_TITLES)  # copy

    if category == "returns":
        # Mandatory returns content in section 1
        elements.append(Paragraph("1. General Return Conditions", STYLES["heading1"]))
        elements.append(Paragraph(MANDATORY_RETURNS_TEXT, STYLES["body"]))
        elements.append(Paragraph(
            _gen_paragraph(random.randint(2, 3), category, variant), STYLES["body"]
        ))
        elements.append(Paragraph("1.1 Return Eligibility Checklist", STYLES["heading2"]))
        for item in RETURNS_CHECKLIST:
            elements.append(Paragraph(item, STYLES["numbered"]))
        elements.append(Spacer(1, 3 * mm))
        elements.append(Paragraph(
            _gen_paragraph(random.randint(2, 3), category, variant), STYLES["body"]
        ))

        # Additional sections for returns
        remaining_sections = [s for s in section_pool if s != "General Return Conditions"]
        num_extra = random.randint(5, 7)
        chosen = random.sample(remaining_sections, min(num_extra, len(remaining_sections)))
        for i, sec_title in enumerate(chosen, 2):
            _build_section(elements, i, sec_title, category, variant, subsection_pool)
            if random.random() < 0.35:
                elements.append(PageBreak())
    else:
        # Generic flow for all other categories
        num_sections = random.randint(5, 8)
        chosen_sections = random.sample(section_pool, min(num_sections, len(section_pool)))
        for i, sec_title in enumerate(chosen_sections, 1):
            _build_section(elements, i, sec_title, category, variant, subsection_pool)
            if random.random() < 0.30:
                elements.append(PageBreak())

    # ---- Contact & support ----
    elements.append(Spacer(1, 6 * mm))
    elements.append(Paragraph("Contact and Support", STYLES["heading1"]))
    elements.append(Paragraph(
        "For questions or concerns about this policy, please contact RetailCo "
        "through any of the following channels:",
        STYLES["body"],
    ))
    contact_items = [
        "1. Phone: 1300-RETAIL (1300-738-245), Monday to Friday 8:00 AM \u2013 8:00 PM AEST.",
        "2. Email: support@retailco.com.au \u2014 responses within 24 hours.",
        "3. Live Chat: Available at retailco.com.au during business hours.",
        "4. In-Store: Visit any of our 200+ RetailCo locations across Australia.",
        "5. Gold Status Concierge: 1300-GOLD-RC \u2014 priority support for Gold Status members.",
    ]
    for item in contact_items:
        elements.append(Paragraph(item, STYLES["numbered"]))
    elements.append(Spacer(1, 4 * mm))

    # ---- Document control table ----
    elements.append(Paragraph("Document Control", STYLES["heading1"]))
    elements.append(_document_control_table(full_title, version, effective_date, category))
    elements.append(Spacer(1, 8 * mm))

    # ---- Confidentiality notice ----
    elements.append(Paragraph(
        f"\u00a9 {datetime.now().year} RetailCo Pty Ltd (ABN 12 345 678 901). "
        "This document is the property of RetailCo Pty Ltd. Unauthorised reproduction "
        "or distribution is prohibited. For the latest version, visit the RetailCo "
        "Policy Portal at retailco.com.au/policies or contact your store manager.",
        STYLES["footer"],
    ))

    doc.build(elements)
    return filepath


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    total_expected = sum(len(variants) for variants in CATEGORIES.values())
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Generating {total_expected} policy PDFs across {len(CATEGORIES)} categories...\n")

    count = 0
    for cat_idx, (category, variants) in enumerate(CATEGORIES.items(), 1):
        cat_display = CATEGORY_DISPLAY.get(category, category.replace("_", " ").title())
        print(f"[{cat_idx:>2}/{len(CATEGORIES)}] {cat_display}")
        for variant in variants:
            count += 1
            filepath = generate_policy_pdf(category, variant, OUTPUT_DIR)
            print(f"       {count:>3}/{total_expected}  {filepath.name}")

    print(f"\nDone! Generated {count} policy PDFs in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
