
# Packaging BOM Costing Estimator

This version supports Excel upload and editable BOM master data.

## New capability
- Upload an Excel workbook with sheet name `BOM_Master_Data`
- Edit BOM rows directly inside the Streamlit app
- Select a scenario and instantly recalculate packaging cost
- Download the edited BOM master workbook
- Download a costing workbook containing summary, breakdown, sensitivity, and master data

## Required master data columns
- scenario_name
- package_family
- material_system
- annual_volume
- bottle_weight_g
- bottle_material_price_per_kg
- cap_weight_g
- cap_material_price_per_kg
- label_cost_per_unit
- shrink_cost_per_bundle
- bottles_per_bundle
- carton_cost_per_carton
- bottles_per_carton
- pallet_cost_per_pallet
- cartons_per_pallet
- scrap_bottle_percent
- scrap_cap_percent
- secondary_loss_percent
- pallet_loss_percent
- direct_labor_per_1000
- conversion_overhead_per_1000
- logistics_per_pallet
- benchmark_total_cost_per_unit

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Workflow
1. Download the provided Excel template workbook.
2. Edit BOM rows in Excel.
3. Upload the workbook into the app.
4. Review scenario economics and export the updated workbook.
