"""Deterministic neighborhood seed dataset for ExpiryRadar.

Provides:
- 24 realistic clearance deals across 8 stores (3 supermarkets, 3 bakeries,
  2 pharmacies) and 5 categories (Bakery, Dairy, Pharmacy, Produce, Ready-to-Eat).
- Balanced non-sequential deal_id insertion order so DealBST builds a well-balanced
  tree immediately on launch.
- 4 deliberate expiry waves (6 deals each):
    * Wave A (0.3h - 0.9h): Active in UrgentAlertTicker (CLL) on boot; prunes on +1h.
    * Wave B (1.2h - 1.9h): Promotes into UrgentAlertTicker (CLL) on +1h; prunes on +2h.
    * Wave C (2.2h - 3.0h): Promotes on +2h; prunes on +3h.
    * Wave D (3.5h - 7.0h): Longer-window deals keeping feed active across demos.
- Hyperlocal store-mall-category graph specification for StoreNetworkGraph BFS.
"""

from __future__ import annotations

from dsa.models import Deal

SEED_CATEGORIES: tuple[str, ...] = (
    "Bakery",
    "Dairy",
    "Pharmacy",
    "Produce",
    "Ready-to-Eat",
)

SEED_MALLS: tuple[tuple[str, str], ...] = (
    ("Downtown Galleria", "Central District"),
    ("Metro Walk Plaza", "Westside Corridor"),
    ("Creekside Commons", "Harborfront"),
)

# (store_name, store_type, zone)
SEED_STORES: tuple[tuple[str, str, str], ...] = (
    ("GreenLeaf Supermarket", "Supermarket", "Central District"),
    ("Golden Crust Bakery", "Bakery", "Central District"),
    ("CarePlus Pharmacy", "Pharmacy", "Central District"),
    ("FreshMart Express", "Supermarket", "Westside Corridor"),
    ("Sunrise Boulangerie", "Bakery", "Westside Corridor"),
    ("MediQuick Pharmacy", "Pharmacy", "Westside Corridor"),
    ("Harvest Grocers", "Supermarket", "Harborfront"),
    ("Artisan Loaf Co.", "Bakery", "Harborfront"),
)


def get_seed_deals() -> list[Deal]:
    """Return 24 fresh Deal instances ordered for balanced BST insertion.

    Every call creates new Deal objects so resetting the demo never shares
    mutated hours_until_expiry values from a prior session.
    """
    return [
        # Root & upper BST levels (median-first order: 150, 125, 175, 112, 138, 162, 188)
        Deal(
            deal_id=150,
            item_name="Artisan Sourdough Boule",
            store_name="Golden Crust Bakery",
            category="Bakery",
            original_price=7.50,
            discounted_price=2.25,
            hours_until_expiry=0.4,  # Wave A (Urgent CLL)
        ),
        Deal(
            deal_id=125,
            item_name="Organic Greek Yogurt (500g)",
            store_name="GreenLeaf Supermarket",
            category="Dairy",
            original_price=6.00,
            discounted_price=2.40,
            hours_until_expiry=1.3,  # Wave B (Promotes to CLL on +1h)
        ),
        Deal(
            deal_id=175,
            item_name="Vitamin C Effervescent Pack (20s)",
            store_name="CarePlus Pharmacy",
            category="Pharmacy",
            original_price=14.00,
            discounted_price=5.60,
            hours_until_expiry=2.4,  # Wave C
        ),
        Deal(
            deal_id=112,
            item_name="Butter Croissant 4-Pack",
            store_name="Sunrise Boulangerie",
            category="Bakery",
            original_price=9.00,
            discounted_price=2.70,
            hours_until_expiry=0.6,  # Wave A (Urgent CLL)
        ),
        Deal(
            deal_id=138,
            item_name="Baby Spinach & Kale Salad Box",
            store_name="FreshMart Express",
            category="Produce",
            original_price=5.50,
            discounted_price=1.95,
            hours_until_expiry=0.8,  # Wave A (Urgent CLL)
        ),
        Deal(
            deal_id=162,
            item_name="Grilled Chicken Quinoa Bowl",
            store_name="Harvest Grocers",
            category="Ready-to-Eat",
            original_price=11.00,
            discounted_price=4.40,
            hours_until_expiry=1.5,  # Wave B
        ),
        Deal(
            deal_id=188,
            item_name="Probiotic Immunity Capsules (30s)",
            store_name="MediQuick Pharmacy",
            category="Pharmacy",
            original_price=22.00,
            discounted_price=11.00,
            hours_until_expiry=4.5,  # Wave D
        ),
        # Lower BST levels (well distributed across subtrees)
        Deal(
            deal_id=104,
            item_name="Cinnamon Brioche Swirl (2-Pack)",
            store_name="Artisan Loaf Co.",
            category="Bakery",
            original_price=8.00,
            discounted_price=2.40,
            hours_until_expiry=0.3,  # Wave A (Urgent CLL - soonest!)
        ),
        Deal(
            deal_id=118,
            item_name="Farmhouse Whole Milk (2L)",
            store_name="FreshMart Express",
            category="Dairy",
            original_price=4.80,
            discounted_price=2.15,
            hours_until_expiry=1.8,  # Wave B
        ),
        Deal(
            deal_id=131,
            item_name="Ripe Hass Avocados (Bag of 4)",
            store_name="GreenLeaf Supermarket",
            category="Produce",
            original_price=7.00,
            discounted_price=2.80,
            hours_until_expiry=0.9,  # Wave A (Urgent CLL)
        ),
        Deal(
            deal_id=144,
            item_name="Fresh Sushi Salmon Maki Tray",
            store_name="GreenLeaf Supermarket",
            category="Ready-to-Eat",
            original_price=13.50,
            discounted_price=4.05,
            hours_until_expiry=0.5,  # Wave A (Urgent CLL)
        ),
        Deal(
            deal_id=156,
            item_name="Aged Cheddar Slices (250g)",
            store_name="Harvest Grocers",
            category="Dairy",
            original_price=6.50,
            discounted_price=3.25,
            hours_until_expiry=2.8,  # Wave C
        ),
        Deal(
            deal_id=168,
            item_name="Electrolyte Hydration Sachets (10s)",
            store_name="CarePlus Pharmacy",
            category="Pharmacy",
            original_price=12.00,
            discounted_price=5.40,
            hours_until_expiry=5.0,  # Wave D
        ),
        Deal(
            deal_id=181,
            item_name="Rosemary Focaccia Slab",
            store_name="Golden Crust Bakery",
            category="Bakery",
            original_price=6.80,
            discounted_price=2.70,
            hours_until_expiry=1.2,  # Wave B
        ),
        Deal(
            deal_id=195,
            item_name="Honeycrisp Apples (1.5kg Bag)",
            store_name="Harvest Grocers",
            category="Produce",
            original_price=8.50,
            discounted_price=4.25,
            hours_until_expiry=6.0,  # Wave D
        ),
        Deal(
            deal_id=108,
            item_name="Blueberry Oat Muffin 4-Pack",
            store_name="Sunrise Boulangerie",
            category="Bakery",
            original_price=8.50,
            discounted_price=3.40,
            hours_until_expiry=1.6,  # Wave B
        ),
        Deal(
            deal_id=121,
            item_name="Kefir Berry Probiotic Drink (750ml)",
            store_name="FreshMart Express",
            category="Dairy",
            original_price=5.20,
            discounted_price=2.35,
            hours_until_expiry=2.2,  # Wave C
        ),
        Deal(
            deal_id=134,
            item_name="Mediterranean Falafel Wrap",
            store_name="FreshMart Express",
            category="Ready-to-Eat",
            original_price=8.00,
            discounted_price=3.20,
            hours_until_expiry=1.9,  # Wave B
        ),
        Deal(
            deal_id=147,
            item_name="Fresh Strawberries Punnet (400g)",
            store_name="GreenLeaf Supermarket",
            category="Produce",
            original_price=6.20,
            discounted_price=2.50,
            hours_until_expiry=2.5,  # Wave C
        ),
        Deal(
            deal_id=159,
            item_name="Protein Recovery Shake (6-Pack)",
            store_name="MediQuick Pharmacy",
            category="Pharmacy",
            original_price=18.00,
            discounted_price=8.10,
            hours_until_expiry=3.8,  # Wave D
        ),
        Deal(
            deal_id=171,
            item_name="Multigrain Baguette Duo",
            store_name="Artisan Loaf Co.",
            category="Bakery",
            original_price=6.00,
            discounted_price=2.40,
            hours_until_expiry=2.6,  # Wave C
        ),
        Deal(
            deal_id=184,
            item_name="Roasted Tomato Basil Soup Cup",
            store_name="Harvest Grocers",
            category="Ready-to-Eat",
            original_price=6.50,
            discounted_price=2.95,
            hours_until_expiry=2.9,  # Wave C
        ),
        Deal(
            deal_id=191,
            item_name="Almond Milk Barista Blend (1L)",
            store_name="GreenLeaf Supermarket",
            category="Dairy",
            original_price=4.50,
            discounted_price=2.25,
            hours_until_expiry=5.5,  # Wave D
        ),
        Deal(
            deal_id=198,
            item_name="Herbal Throat Lozenges Twin-Pack",
            store_name="CarePlus Pharmacy",
            category="Pharmacy",
            original_price=10.50,
            discounted_price=5.25,
            hours_until_expiry=7.0,  # Wave D
        ),
    ]


def get_seed_network_spec() -> tuple[
    list[tuple[str, str, str]],
    list[tuple[str, str, str, str]],
]:
    """Return hyperlocal graph vertices and undirected edges for StoreNetworkGraph.

    Returns:
        vertices: list of (name, vertex_type, zone)
        edges: list of (name_a, name_b, edge_type, label)
    """
    vertices: list[tuple[str, str, str]] = []

    for mall_name, zone in SEED_MALLS:
        vertices.append((mall_name, "MALL", zone))

    for store_name, _store_type, zone in SEED_STORES:
        vertices.append((store_name, "STORE", zone))

    for category_name in SEED_CATEGORIES:
        vertices.append((category_name, "CATEGORY", "All Zones"))

    # Walking proximity links between stores, malls, and neighboring hubs
    edges: list[tuple[str, str, str, str]] = [
        # Central District — Downtown Galleria hub
        ("GreenLeaf Supermarket", "Downtown Galleria", "WALKING", "Inside mall (Ground)"),
        ("Golden Crust Bakery", "Downtown Galleria", "WALKING", "Inside mall (Atrium)"),
        ("CarePlus Pharmacy", "Downtown Galleria", "WALKING", "150m walk"),
        ("GreenLeaf Supermarket", "Golden Crust Bakery", "WALKING", "80m across arcade"),
        # Westside Corridor — Metro Walk Plaza hub
        ("FreshMart Express", "Metro Walk Plaza", "WALKING", "Inside plaza"),
        ("Sunrise Boulangerie", "Metro Walk Plaza", "WALKING", "120m walk"),
        ("MediQuick Pharmacy", "Metro Walk Plaza", "WALKING", "200m walk"),
        ("FreshMart Express", "Sunrise Boulangerie", "WALKING", "95m walk"),
        # Harborfront — Creekside Commons hub
        ("Harvest Grocers", "Creekside Commons", "WALKING", "Inside commons"),
        ("Artisan Loaf Co.", "Creekside Commons", "WALKING", "110m walk"),
        ("Harvest Grocers", "Artisan Loaf Co.", "WALKING", "140m promenade"),
        # Inter-hub pedestrian / transit connectors
        ("Downtown Galleria", "Metro Walk Plaza", "WALKING", "450m boulevard walk"),
        ("Metro Walk Plaza", "Creekside Commons", "WALKING", "520m waterfront path"),
        ("CarePlus Pharmacy", "MediQuick Pharmacy", "WALKING", "480m clinic street"),
        # Store <-> Category stock affinity edges
        ("GreenLeaf Supermarket", "Dairy", "CATEGORY", "Stocks Dairy"),
        ("GreenLeaf Supermarket", "Produce", "CATEGORY", "Stocks Produce"),
        ("GreenLeaf Supermarket", "Ready-to-Eat", "CATEGORY", "Stocks Ready-to-Eat"),
        ("Golden Crust Bakery", "Bakery", "CATEGORY", "Stocks Bakery"),
        ("CarePlus Pharmacy", "Pharmacy", "CATEGORY", "Stocks Pharmacy"),
        ("FreshMart Express", "Dairy", "CATEGORY", "Stocks Dairy"),
        ("FreshMart Express", "Produce", "CATEGORY", "Stocks Produce"),
        ("FreshMart Express", "Ready-to-Eat", "CATEGORY", "Stocks Ready-to-Eat"),
        ("Sunrise Boulangerie", "Bakery", "CATEGORY", "Stocks Bakery"),
        ("MediQuick Pharmacy", "Pharmacy", "CATEGORY", "Stocks Pharmacy"),
        ("Harvest Grocers", "Dairy", "CATEGORY", "Stocks Dairy"),
        ("Harvest Grocers", "Produce", "CATEGORY", "Stocks Produce"),
        ("Harvest Grocers", "Ready-to-Eat", "CATEGORY", "Stocks Ready-to-Eat"),
        ("Artisan Loaf Co.", "Bakery", "CATEGORY", "Stocks Bakery"),
    ]

    return vertices, edges
