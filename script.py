
from pathlib import Path
import textwrap

base = Path('output/material-costing-simulator-streamlit')

app_py = '''
import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime
from costing_engine import (
    build_scenario_from_row,
    summarize_bom_scenario,
    simulate_bom_sensitivity_grid,
    aggregate_procurement_summary,
    aggregate_by_dimension,
    supplier_quote_comparison,
    best_sourcing_mix,
)
from benchmark_data import load_bom_master_data, load_supplier_quotes_data

st.set_page_config(
    page_title="Packaging Costing & Sourcing Portal",
    page_icon="📦",
    layout="wide",
)

st.markdown(
    """
<style>
.block-container {padding-top: 0.6rem; padding-bottom: 1.2rem;}
[data-testid='stMetricValue'] {font-weight: 700;}
.hero {padding: 0.2rem 0 0.8rem 0;}
.small-note {color:#6b7280;font-size:0.9rem;}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class='hero'>
<h1>Packaging Costing & Sourcing Portal</h1>
<p>Multi-scenario view for manufacturers & suppliers to upload data, benchmark costs, and compare sourcing options.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# Sidebar: role + uploads + sourcing weights
# ---------------------------------------------------------------------
with st.sidebar:
    st.header("Who are you?")
    role = st.radio(
        "Select your role",
        ["Manufacturer", "Supplier", "Analyst"],
        index=0,
    )

    st.divider()
    st.header("Upload workbooks")
    uploaded_bom = st.file_uploader(
        "BOM master workbook (BOM_Master_Data)",
        type=["xlsx"],
        key="bom",
    )
    uploaded_quotes = st.file_uploader(
        "Supplier quotes workbook (Supplier_Quotes)",
        type=["xlsx"],
        key="quotes",
    )
    st.caption(
        "If you skip upload, synthetic demo data will be used for 3 suppliers and 2 SKUs."
    )

    st.divider()
    st.header("Sourcing weights")
    cost_weight = st.slider("Cost weight", 0.0, 1.0, 0.6, 0.05)
    commercial_weight = 1.0 - cost_weight
    st.caption(f"Commercial weight: {commercial_weight:.2f}")

# ---------------------------------------------------------------------
# Load data (demo synthetic if no uploads)
# ---------------------------------------------------------------------
master_df = load_bom_master_data(uploaded_bom).fillna(0)
quotes_df = load_supplier_quotes_data(uploaded_quotes).fillna(0)

# ---------------------------------------------------------------------
# Tabs: multi-scenario view & dashboards
# ---------------------------------------------------------------------
main_tab, sourcing_tab, supplier_tab = st.tabs([
    "📊 Manufacturer Scenarios",
    "📦 Sourcing Dashboard",
    "🏭 Supplier View",
])

# ---------------------------------------------------------------------
# Tab 1: Multi-scenario manufacturer view
# ---------------------------------------------------------------------
with main_tab:
    st.subheader("Multi-scenario BOM view (Manufacturer)")
    st.caption(
        "Each row in BOM master is one scenario (SKU × plant × line). Manufacturers can paste or upload their BOMs here."
    )

    edited_df = st.data_editor(
        master_df,
        use_container_width=True,
        num_rows="dynamic",
        key="bom_editor",
    )

    if edited_df.empty:
        st.warning("No BOM data available. Upload a workbook or add rows.")
    else:
        # Multi-scenario selection
        scenario_filter_col1, scenario_filter_col2 = st.columns(2)
        with scenario_filter_col1:
            plant_filter = st.multiselect(
                "Filter by plant",
                sorted(edited_df["plant_name"].astype(str).unique()),
            )
        with scenario_filter_col2:
            sku_filter = st.multiselect(
                "Filter by SKU",
                sorted(edited_df["sku_name"].astype(str).unique()),
            )

        filtered_df = edited_df.copy()
        if plant_filter:
            filtered_df = filtered_df[
                filtered_df["plant_name"].astype(str).isin(plant_filter)
            ]
        if sku_filter:
            filtered_df = filtered_df[
                filtered_df["sku_name"].astype(str).isin(sku_filter)
            ]

        st.markdown("### Active scenarios table")
        st.dataframe(filtered_df, use_container_width=True)

        # Choose one scenario for deep dive
        st.markdown("### Single scenario analysis")
        scenario_ids = filtered_df["scenario_name"].astype(str).tolist()
        if scenario_ids:
            selected_scenario_name = st.selectbox(
                "Pick a scenario for detailed costing", scenario_ids
            )
            active_row = (
                filtered_df.loc[
                    filtered_df["scenario_name"].astype(str)
                    == selected_scenario_name
                ]
                .iloc[0]
                .to_dict()
            )

            scenario_obj = build_scenario_from_row(active_row)
            summary = summarize_bom_scenario(scenario_obj)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric(
                "Total pack cost / bottle",
                f"{summary['total_cost_per_unit']:.4f}",
            )
            c2.metric(
                "Annual packaging cost",
                f"{summary['annual_total_packaging_cost']:.0f}",
            )
            c3.metric(
                "Benchmark gap / bottle",
                f"{summary['gap_vs_benchmark_per_unit']:.4f}",
            )
            c4.metric(
                "Annual gap vs benchmark",
                f"{summary['annual_gap_vs_benchmark']:.0f}",
            )

            breakdown_df = pd.DataFrame(
                [
                    {
                        "component": "Bottle",
                        "cost_per_unit": summary["bottle_cost_per_unit"],
                    },
                    {
                        "component": "Cap",
                        "cost_per_unit": summary["cap_cost_per_unit"],
                    },
                    {
                        "component": "Label",
                        "cost_per_unit": summary["label_cost_per_unit"],
                    },
                    {
                        "component": "Shrink",
                        "cost_per_unit": summary["shrink_cost_per_unit"],
                    },
                    {
                        "component": "Carton",
                        "cost_per_unit": summary["carton_cost_per_unit"],
                    },
                    {
                        "component": "Pallet",
                        "cost_per_unit": summary["pallet_cost_per_unit"],
                    },
                    {
                        "component": "Labor",
                        "cost_per_unit": summary["labor_cost_per_unit"],
                    },
                    {
                        "component": "Overhead",
                        "cost_per_unit": summary["overhead_cost_per_unit"],
                    },
                    {
                        "component": "Logistics",
                        "cost_per_unit": summary["logistics_cost_per_unit"],
                    },
                ]
            )
            breakdown_df["annual_cost"] = (
                breakdown_df["cost_per_unit"] * scenario_obj.annual_volume
            )
            st.markdown("#### Cost breakdown per component")
            st.dataframe(breakdown_df, use_container_width=True)

            # Simple sensitivity for manufacturer
            st.markdown("#### Resin price & volume sensitivity (quick grid)")
            price_points = [
                round(
                    scenario_obj.bottle_material_price_per_kg * x, 2
                )
                for x in [0.9, 1.0, 1.1]
            ]
            volume_points = [
                max(1000, int(scenario_obj.annual_volume * x))
                for x in [0.85, 1.0, 1.15]
            ]
            sens_df = simulate_bom_sensitivity_grid(
                scenario_obj,
                bottle_material_prices=price_points,
                annual_volumes=volume_points,
            )
            st.dataframe(sens_df, use_container_width=True)

# ---------------------------------------------------------------------
# Tab 2: Sourcing dashboard (Analyst / Manufacturer)
# ---------------------------------------------------------------------
with sourcing_tab:
    st.subheader("Sourcing dashboard (multi-SKU, multi-supplier)")

    if master_df.empty:
        st.warning("No BOM data for sourcing dashboard.")
    else:
        procurement_summary_df = aggregate_procurement_summary(master_df)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric(
            "Total bottle spend",
            f"{procurement_summary_df['annual_bottle_spend'].sum():.0f}",
        )
        k2.metric(
            "Total cap spend",
            f"{procurement_summary_df['annual_cap_spend'].sum():.0f}",
        )
        k3.metric(
            "Total label spend",
            f"{procurement_summary_df['annual_label_spend'].sum():.0f}",
        )
        k4.metric(
            "Total packaging spend",
            f"{procurement_summary_df['annual_total_packaging_cost'].sum():.0f}",
        )

        st.markdown("### Aggregation views (plant / market / channel)")
        agg_choice = st.selectbox(
            "Aggregate procurement by",
            [
                "plant_region",
                "plant_name",
                "package_family",
                "customer",
                "market",
                "channel",
            ],
        )
        agg_df = aggregate_by_dimension(master_df, agg_choice)
        st.dataframe(agg_df, use_container_width=True)

        st.markdown("### Supplier quotes overview")
        edited_quotes_df = st.data_editor(
            quotes_df,
            use_container_width=True,
            num_rows="dynamic",
            key="quote_editor_dashboard",
        )
        quote_compare_df = supplier_quote_comparison(
            edited_quotes_df,
            cost_weight=cost_weight,
            commercial_weight=commercial_weight,
        )
        st.dataframe(quote_compare_df, use_container_width=True)

        st.markdown("### Recommended sourcing mix by region / plant")
        recommendation_level = st.selectbox(
            "Recommend by",
            ["plant_region", "plant_name", "customer", "market", "channel"],
        )
        best_mix_df = best_sourcing_mix(
            master_df,
            edited_quotes_df,
            level=recommendation_level,
            cost_weight=cost_weight,
            commercial_weight=commercial_weight,
        )

        b1, b2, b3 = st.columns(3)
        b1.metric(
            "Recommended annual landed spend",
            f"{best_mix_df['recommended_annual_landed_spend'].sum():.0f}",
        )
        b2.metric(
            "Potential annual savings vs current",
            f"{best_mix_df['annual_savings_vs_current'].sum():.0f}",
        )
        b3.metric(
            "Components covered",
            f"{best_mix_df['component'].nunique()}",
        )

        st.dataframe(best_mix_df, use_container_width=True)

        st.markdown("### Export sourcing dashboard workbook")
        report_buffer = BytesIO()
        summary_stub = pd.DataFrame(
            [
                {
                    "generated_at": datetime.now().isoformat(
                        timespec="seconds"
                    ),
                    "note": "Sourcing dashboard export",
                }
            ]
        )
        with pd.ExcelWriter(report_buffer, engine="openpyxl") as writer:
            master_df.to_excel(
                writer, index=False, sheet_name="BOM_Master_Data"
            )
            edited_quotes_df.to_excel(
                writer, index=False, sheet_name="Supplier_Quotes"
            )
            procurement_summary_df.to_excel(
                writer,
                index=False,
                sheet_name="procurement_summary_by_sku",
            )
            agg_df.to_excel(
                writer,
                index=False,
                sheet_name=f"procurement_by_{agg_choice[:25]}",
            )
            quote_compare_df.to_excel(
                writer,
                index=False,
                sheet_name="supplier_quote_comparison",
            )
            best_mix_df.to_excel(
                writer,
                index=False,
                sheet_name="best_sourcing_mix",
            )
            summary_stub.to_excel(
                writer, index=False, sheet_name="meta"
            )

        st.download_button(
            "Download sourcing dashboard workbook",
            data=report_buffer.getvalue(),
            file_name="sourcing_dashboard.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

# ---------------------------------------------------------------------
# Tab 3: Supplier view (for sharing link with suppliers)
# ---------------------------------------------------------------------
with supplier_tab:
    st.subheader("Supplier self-service view")
    st.caption(
        "Suppliers can paste or upload their own quotes here (component, region, plant) to see how they rank on landed cost and commercial terms."
    )

    supplier_quotes_df = st.data_editor(
        quotes_df,
        use_container_width=True,
        num_rows="dynamic",
        key="supplier_quote_editor",
    )

    st.markdown("### Ranking vs peers (3-supplier synthetic demo included)")
    supplier_compare_df = supplier_quote_comparison(
        supplier_quotes_df,
        cost_weight=cost_weight,
        commercial_weight=commercial_weight,
    )
    st.dataframe(supplier_compare_df, use_container_width=True)

    st.markdown("### Download your quote template")
    template_buffer = BytesIO()
    supplier_quotes_df.head(0).to_excel(
        template_buffer, index=False, sheet_name="Supplier_Quotes"
    )
    st.download_button(
        "Download empty Supplier_Quotes template",
        data=template_buffer.getvalue(),
        file_name="supplier_quotes_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    st.markdown(
        "<p class='small-note'>Share this web app URL with selected suppliers so they can upload their own quotes and instantly see how they compare on landed cost and commercial strength.</p>",
        unsafe_allow_html=True,
    )
'''

(base / 'app.py').write_text(textwrap.dedent(app_py), encoding='utf-8')

print('updated multi-scenario web app app.py')


