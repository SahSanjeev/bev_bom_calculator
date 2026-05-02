
import pandas as pd

# Default BOM master data (you can edit or expand this)
TEMPLATE_BOM = [
    {
        "scenario_name": "500 ml Water Retail Pack Pune",
        "plant_region": "West India",
        "plant_name": "Pune Plant",
        "line_name": "Line 1",
        "sku_name": "500 ml Water SKU A",
        "package_family": "500 ml Still Water PET",
        "material_system": "PET bottle + cap + label + shrink + carton + pallet",
        "annual_volume": 25_000_000,
        "bottle_weight_g": 9.5,
        "bottle_material_price_per_kg": 95.0,
        "cap_weight_g": 1.8,
        "cap_material_price_per_kg": 120.0,
        "label_cost_per_unit": 0.32,
        "shrink_cost_per_bundle": 2.4,
        "bottles_per_bundle": 12,
        "carton_cost_per_carton": 18.0,
        "bottles_per_carton": 24,
        "pallet_cost_per_pallet": 850.0,
        "cartons_per_pallet": 70,
        "scrap_bottle_percent": 2.0,
        "scrap_cap_percent": 1.0,
        "secondary_loss_percent": 1.0,
        "pallet_loss_percent": 0.5,
        "direct_labor_per_1000": 180.0,
        "conversion_overhead_per_1000": 120.0,
        "logistics_per_pallet": 150.0,
        "benchmark_total_cost_per_unit": 2.95,
    },
    {
        "scenario_name": "1 L Water Export Pack Dubai",
        "plant_region": "Middle East",
        "plant_name": "Dubai Plant",
        "line_name": "Line 3",
        "sku_name": "1 L Water SKU Export",
        "package_family": "1 L Still Water PET",
        "material_system": "PET bottle + cap + wrap label + shrink + carton + pallet",
        "annual_volume": 35_000_000,
        "bottle_weight_g": 18.5,
        "bottle_material_price_per_kg": 95.0,
        "cap_weight_g": 2.2,
        "cap_material_price_per_kg": 120.0,
        "label_cost_per_unit": 0.45,
        "shrink_cost_per_bundle": 3.6,
        "bottles_per_bundle": 12,
        "carton_cost_per_carton": 26.0,
        "bottles_per_carton": 12,
        "pallet_cost_per_pallet": 900.0,
        "cartons_per_pallet": 60,
        "scrap_bottle_percent": 2.0,
        "scrap_cap_percent": 1.0,
        "secondary_loss_percent": 1.0,
        "pallet_loss_percent": 0.5,
        "direct_labor_per_1000": 220.0,
        "conversion_overhead_per_1000": 160.0,
        "logistics_per_pallet": 180.0,
        "benchmark_total_cost_per_unit": 4.90,
    },
]

# Default supplier quote data (per component and plant)
TEMPLATE_QUOTES = [
    {
        "plant_region": "West India",
        "plant_name": "Pune Plant",
        "component": "bottle",
        "vendor_name": "Vendor PET Alpha",
        "quoted_unit_cost": 96.0,
        "freight_per_uom": 1.5,
        "duty_per_uom": 0.0,
        "insurance_per_uom": 0.2,
        "other_cost_per_uom": 0.3,
        "uom": "kg",
        "moq": 10_000,
        "incoterm": "Delivered",
        "payment_terms": "Net 30",
        "lead_time_days": 14,
        "payment_term_score": 8,
        "incoterm_score": 9,
        "lead_time_score": 8,
        "quality_score": 9,
    },
    {
        "plant_region": "West India",
        "plant_name": "Pune Plant",
        "component": "bottle",
        "vendor_name": "Vendor PET Beta",
        "quoted_unit_cost": 94.5,
        "freight_per_uom": 2.5,
        "duty_per_uom": 0.0,
        "insurance_per_uom": 0.2,
        "other_cost_per_uom": 0.4,
        "uom": "kg",
        "moq": 20_000,
        "incoterm": "FOB",
        "payment_terms": "Advance 30/70",
        "lead_time_days": 21,
        "payment_term_score": 6,
        "incoterm_score": 6,
        "lead_time_score": 6,
        "quality_score": 8,
    },
    # ... cap, label, shrink, carton, pallet, and Middle East examples ...
]

def load_bom_master_data(uploaded_file=None) -> pd.DataFrame:
    """
    Load BOM master data from Excel, or fall back to TEMPLATE_BOM.
    Expected sheet name: BOM_Master_Data
    """
    if uploaded_file is None:
        return pd.DataFrame(TEMPLATE_BOM)
    return pd.read_excel(uploaded_file, sheet_name="BOM_Master_Data")

def load_supplier_quotes_data(uploaded_file=None) -> pd.DataFrame:
    """
    Load supplier quotes from Excel, or fall back to TEMPLATE_QUOTES.
    Expected sheet name: Supplier_Quotes
    """
    if uploaded_file is None:
        return pd.DataFrame(TEMPLATE_QUOTES)
    return pd.read_excel(uploaded_file, sheet_name="Supplier_Quotes")
