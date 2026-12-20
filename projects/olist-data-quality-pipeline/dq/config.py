"""Pipeline settings in one place so a run is reproducible and easy to tune."""
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
WAREHOUSE = PROJECT_DIR / "data" / "warehouse.db"
REPORT_DIR = PROJECT_DIR / "reports"

# Official Olist repository (MIT licence): https://github.com/olist/work-at-olist-data
SOURCE_URL = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/{name}"

SOURCES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Columns each file must have before anything else runs (schema contract).
REQUIRED_COLUMNS = {
    "orders": ["order_id", "customer_id", "order_status", "order_purchase_timestamp",
               "order_approved_at", "order_delivered_carrier_date",
               "order_delivered_customer_date", "order_estimated_delivery_date"],
    "order_items": ["order_id", "order_item_id", "product_id", "seller_id",
                    "shipping_limit_date", "price", "freight_value"],
    "payments": ["order_id", "payment_sequential", "payment_type",
                 "payment_installments", "payment_value"],
    "reviews": ["review_id", "order_id", "review_score", "review_creation_date",
                "review_answer_timestamp"],
    "customers": ["customer_id", "customer_unique_id", "customer_zip_code_prefix",
                  "customer_city", "customer_state"],
    "products": ["product_id", "product_category_name", "product_weight_g"],
    "sellers": ["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"],
    "geolocation": ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng",
                    "geolocation_city", "geolocation_state"],
    "category_translation": ["product_category_name", "product_category_name_english"],
}

TIMESTAMP_COLUMNS = {
    "orders": REQUIRED_COLUMNS["orders"][3:],
    "order_items": ["shipping_limit_date"],
    "reviews": ["review_creation_date", "review_answer_timestamp"],
}

ORDER_STATUSES = {"created", "approved", "invoiced", "processing", "shipped",
                  "delivered", "canceled", "unavailable"}
PAYMENT_TYPES = {"credit_card", "boleto", "voucher", "debit_card"}
BRAZIL_STATES = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS",
                 "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC",
                 "SP", "SE", "TO"}
# Bounding box of Brazil, used to catch impossible coordinates.
BRAZIL_BBOX = {"lat_min": -33.75, "lat_max": 5.27, "lng_min": -73.99, "lng_max": -34.79}

# Two categories in the product table are missing from the official translation file.
EXTRA_CATEGORY_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparers",
}

# Payments may differ from items + freight by this much (BRL) before an order is flagged.
RECONCILIATION_TOLERANCE = 1.00
# The run fails (non-zero exit) if critical checks reject more than this share of any table.
MAX_CRITICAL_FAILURE_RATE = 0.001
