from dataclasses import dataclass
import pandas as pd
import math


@dataclass
class BOMScenario:
    scenario_name: str
    package_family: str
    material_system: str
    annual_volume: int
    bottle_weight_g: float
    bottle_material_price_per_kg: float
    cap_weight_g: float
    cap_material_price_per_kg: float
    label_cost_per_unit: float
    shrink_cost_per_bundle: float
    bottles_per_bundle: int
    carton_cost_per_carton: float
    bottles_per_carton: int
    pallet_cost_per_pallet: float
    cartons_per_pallet: int
    scrap_bottle_percent: float = 0.0
    scrap_cap_percent: float = 0.0
    secondary_loss_percent: float = 0.0
    pallet_loss_percent: float = 0.0
    direct_labor_per_1000: float = 0.0
    conversion_overhead_per_1000: float = 0.0
    logistics_per_pallet: float = 0.0
    benchmark_total_cost_per_unit: float = 0.0
    plant_name: str = "Default Plant"
    plant_region: str = "Default Region"
    line_name: str = "Line 1"
    sku_name: str = "SKU 1"

    # --- cost per unit for each component ---

    def bottle_cost_per_unit(self) -> float:
        return (
            self.bottle_weight_g
            / 1000.0
            * self.bottle_material_price_per_kg
            * (1 + self.scrap_bottle_percent / 100.0)
        )

    def cap_cost_per_unit(self) -> float:
        return (
            self.cap_weight_g
            / 1000.0
            * self.cap_material_price_per_kg
            * (1 + self.scrap_cap_percent / 100.0)
        )

    def shrink_cost_unit(self) -> float:
        return (
            self.shrink_cost_per_bundle / self.bottles_per_bundle
            * (1 + self.secondary_loss_percent / 100.0)
        )

    def carton_cost_unit(self) -> float:
        return (
            self.carton_cost_per_carton / self.bottles_per_carton
            * (1 + self.secondary_loss_percent / 100.0)
        )

    def pallet_cost_unit(self) -> float:
        bottles_per_pallet = self.bottles_per_carton * self.cartons_per_pallet
        return (
            self.pallet_cost_per_pallet / bottles_per_pallet
            * (1 + self.pallet_loss_percent / 100.0)
        )

    def labor_cost_unit(self) -> float:
        return self.direct_labor_per_1000 / 1000.0

    def overhead_cost_unit(self) -> float:
        return self.conversion_overhead_per_1000 / 1000.0

    def logistics_cost_unit(self) -> float:
        bottles_per_pallet = self.bottles_per_carton * self.cartons_per_pallet
        return self.logistics_per_pallet / bottles_per_pallet

    def total_cost_per_unit(self) -> float:
        return (
            self.bottle_cost_per_unit()
            + self.cap_cost_per_unit()
            + self.label_cost_per_unit
            + self.shrink_cost_unit()
            + self.carton_cost_unit()
            + self.pallet_cost_unit()
            + self.labor_cost_unit()
            + self.overhead_cost_unit()
            + self.logistics_cost_unit()
        )

    # --- annual totals ---

    def annual_total_packaging_cost(self) -> float:
        return self.total_cost_per_unit() * self.annual_volume

    def gap_vs_benchmark_per_unit(self) -> float:
        return self.total_cost_per_unit() - self.benchmark_total_cost_per_unit

    def annual_gap_vs_benchmark(self) -> float:
        return self.gap_vs_benchmark_per_unit() * self.annual_volume

    # --- annual quantities for procurement aggregation ---

    def annual_bottle_resin_kg(self) -> float:
        return (
            self.bottle_weight_g
            / 1000.0
            * (1 + self.scrap_bottle_percent / 100.0)
            * self.annual_volume
        )

    def annual_cap_resin_kg(self) -> float:
        return (
            self.cap_weight_g
            / 1000.0
            * (1 + self.scrap_cap_percent / 100.0)
            * self.annual_volume
        )

    def annual_labels_units(self) -> float:
        return self.annual_volume

    def annual_shrink_bundles(self) -> int:
        return math.ceil(self.annual_volume / self.bottles_per_bundle)

    def annual_cartons_units(self) -> int:
        return math.ceil(self.annual_volume / self.bottles_per_carton)

    def annual_pallets_units(self) -> int:
        return math.ceil(
            self.annual_volume
            / (self.bottles_per_carton * self.cartons_per_pallet)
        )


def build_scenario_from_row(row: dict) -> BOMScenario:
    return BOMScenario(
        scenario_name=str(row.get("scenario_name", "Scenario")),
        package_family=str(row.get("package_family", "Package")),
        material_system=str(row.get("material_system", "System")),
        annual_volume=int(row.get("annual_volume", 0)),
        bottle_weight_g=float(row.get("bottle_weight_g", 0)),
        bottle_material_price_per_kg=float(
            row.get("bottle_material_price_per_kg", 0)
        ),
        cap_weight_g=float(row.get("cap_weight_g", 0)),
        cap_material_price_per_kg=float(row.get("cap_material_price_per_kg", 0)),
        label_cost_per_unit=float(row.get("label_cost_per_unit", 0)),
        shrink_cost_per_bundle=float(row.get("shrink_cost_per_bundle", 0)),
        bottles_per_bundle=max(1, int(row.get("bottles_per_bundle", 1))),
        carton_cost_per_carton=float(row.get("carton_cost_per_carton", 0)),
        bottles_per_carton=max(1, int(row.get("bottles_per_carton", 1))),
        pallet_cost_per_pallet=float(row.get("pallet_cost_per_pallet", 0)),
        cartons_per_pallet=max(1, int(row.get("cartons_per_pallet", 1))),
        scrap_bottle_percent=float(row.get("scrap_bottle_percent", 0)),
        scrap_cap_percent=float(row.get("scrap_cap_percent", 0)),
        secondary_loss_percent=float(row.get("secondary_loss_percent", 0)),
        pallet_loss_percent=float(row.get("pallet_loss_percent", 0)),
        direct_labor_per_1000=float(row.get("direct_labor_per_1000", 0)),
        conversion_overhead_per_1000=float(
            row.get("conversion_overhead_per_1000", 0)
        ),
        logistics_per_pallet=float(row.get("logistics_per_pallet", 0)),
        benchmark_total_cost_per_unit=float(
            row.get("benchmark_total_cost_per_unit", 0)
        ),
        plant_name=str(row.get("plant_name", "Default Plant")),
        plant_region=str(row.get("plant_region", "Default Region")),
        line_name=str(row.get("line_name", "Line 1")),
        sku_name=str(row.get("sku_name", row.get("scenario_name", "SKU 1"))),
    )


def summarize_bom_scenario(s: BOMScenario) -> dict:
    return {
        "scenario_name": s.scenario_name,
        "package_family": s.package_family,
        "plant_name": s.plant_name,
        "plant_region": s.plant_region,
        "line_name": s.line_name,
        "sku_name": s.sku_name,
        "material_system": s.material_system,
        "annual_volume": s.annual_volume,
        "bottle_cost_per_unit": s.bottle_cost_per_unit(),
        "cap_cost_per_unit": s.cap_cost_per_unit(),
        "label_cost_per_unit": s.label_cost_per_unit,
        "shrink_cost_per_unit": s.shrink_cost_unit(),
        "carton_cost_per_unit": s.carton_cost_unit(),
        "pallet_cost_per_unit": s.pallet_cost_unit(),
        "labor_cost_per_unit": s.labor_cost_unit(),
        "overhead_cost_per_unit": s.overhead_cost_unit(),
        "logistics_cost_per_unit": s.logistics_cost_unit(),
        "total_cost_per_unit": s.total_cost_per_unit(),
        "benchmark_total_cost_per_unit": s.benchmark_total_cost_per_unit,
        "gap_vs_benchmark_per_unit": s.gap_vs_benchmark_per_unit(),
        "annual_total_packaging_cost": s.annual_total_packaging_cost(),
        "annual_gap_vs_benchmark": s.annual_gap_vs_benchmark(),
    }


def simulate_bom_sensitivity_grid(
    base_scenario: BOMScenario,
    bottle_material_prices: list,
    annual_volumes: list,
) -> pd.DataFrame:
    rows = []
    for price in bottle_material_prices:
        for volume in annual_volumes:
            s = BOMScenario(
                **{
                    **base_scenario.__dict__,
                    "bottle_material_price_per_kg": float(price),
                    "annual_volume": int(volume),
                }
            )
            rows.append(
                {
                    "bottle_material_price_per_kg": round(float(price), 2),
                    "annual_volume": int(volume),
                    "total_cost_per_unit": round(
                        s.total_cost_per_unit(), 4
                    ),
                    "annual_total_packaging_cost": round(
                        s.annual_total_packaging_cost(), 2
                    ),
                    "gap_vs_benchmark_per_unit": round(
                        s.gap_vs_benchmark_per_unit(), 4
                    ),
                    "annual_gap_vs_benchmark": round(
                        s.annual_gap_vs_benchmark(), 2
                    ),
                }
            )
    return pd.DataFrame(rows)


def aggregate_procurement_summary(df: pd.DataFrame) -> pd.DataFrame:
    records = []
    for _, row in df.iterrows():
        s = build_scenario_from_row(row.to_dict())
        records.append(
            {
                "plant_region": s.plant_region,
                "plant_name": s.plant_name,
                "line_name": s.line_name,
                "sku_name": s.sku_name,
                "package_family": s.package_family,
                "annual_volume": s.annual_volume,
                "annual_bottle_resin_kg": round(
                    s.annual_bottle_resin_kg(), 2
                ),
                "annual_cap_resin_kg": round(
                    s.annual_cap_resin_kg(), 2
                ),
                "annual_labels_units": int(s.annual_labels_units()),
                "annual_shrink_bundles_units": int(
                    s.annual_shrink_bundles()
                ),
                "annual_cartons_units": int(s.annual_cartons_units()),
                "annual_pallets_units": int(s.annual_pallets_units()),
                "annual_bottle_spend": round(
                    s.bottle_cost_per_unit() * s.annual_volume, 2
                ),
                "annual_cap_spend": round(
                    s.cap_cost_per_unit() * s.annual_volume, 2
                ),
                "annual_label_spend": round(
                    s.label_cost_per_unit * s.annual_volume, 2
                ),
                "annual_shrink_spend": round(
                    s.shrink_cost_unit() * s.annual_volume, 2
                ),
                "annual_carton_spend": round(
                    s.carton_cost_unit() * s.annual_volume, 2
                ),
                "annual_pallet_spend": round(
                    s.pallet_cost_unit() * s.annual_volume, 2
                ),
                "annual_labor_spend": round(
                    s.labor_cost_unit() * s.annual_volume, 2
                ),
                "annual_overhead_spend": round(
                    s.overhead_cost_unit() * s.annual_volume, 2
                ),
                "annual_logistics_spend": round(
                    s.logistics_cost_unit() * s.annual_volume, 2
                ),
                "annual_total_packaging_cost": round(
                    s.annual_total_packaging_cost(), 2
                ),
            }
        )
    return pd.DataFrame(records)


def aggregate_by_dimension(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    base = aggregate_procurement_summary(df)
    value_cols = [c for c in base.columns if c.startswith("annual_")]
    return (
        base.groupby(dimension, dropna=False)[value_cols]
        .sum()
        .reset_index()
    )


# -------------------------------------------------------------------
# Supplier quote comparison and sourcing mix
# -------------------------------------------------------------------
def supplier_quote_comparison(
    quotes_df: pd.DataFrame,
    cost_weight: float = 0.6,
    commercial_weight: float = 0.4,
) -> pd.DataFrame:
    """
    Compute landed cost, commercial score, and a weighted ranking
    per (component, plant_region, plant_name, vendor).
    """
    q = quotes_df.copy()

    q["landed_cost_per_uom"] = (
        q["quoted_unit_cost"]
        + q["freight_per_uom"]
        + q["duty_per_uom"]
        + q["insurance_per_uom"]
        + q["other_cost_per_uom"]
    )

    q["commercial_score"] = (
        q["payment_term_score"]
        + q["incoterm_score"]
        + q["lead_time_score"]
        + q["quality_score"]
    )

    # Lower landed cost is better; higher commercial_score is better.
    # Convert landed cost to a normalized score then blend.
    if len(q) > 0:
        cost_rank = q["landed_cost_per_uom"].rank(
            method="dense", ascending=True
        )
        max_rank = cost_rank.max()
        # Higher is better: cheapest gets highest cost_score
        q["cost_score"] = (max_rank + 1) - cost_rank
        q["weighted_score"] = (
            cost_weight * q["cost_score"]
            + commercial_weight * q["commercial_score"]
        )
    else:
        q["cost_score"] = 0.0
        q["weighted_score"] = 0.0

    q = q.sort_values(
        ["component", "plant_region", "plant_name", "landed_cost_per_uom"],
        ascending=[True, True, True, True],
    )
    return q


def best_sourcing_mix(
    bom_df: pd.DataFrame,
    quotes_df: pd.DataFrame,
    level: str = "plant_region",
    cost_weight: float = 0.6,
    commercial_weight: float = 0.4,
) -> pd.DataFrame:
    """
    For each (level, component), pick best vendor based on
    landed cost + commercial score weights and MOQ suitability.
    """
    q = supplier_quote_comparison(
        quotes_df, cost_weight=cost_weight, commercial_weight=commercial_weight
    )

    procurement = aggregate_procurement_summary(bom_df)

    comp_requirements = []
    for _, r in procurement.iterrows():
        comp_requirements.extend(
            [
                {
                    level: r[level],
                    "component": "bottle",
                    "required_qty": r["annual_bottle_resin_kg"],
                    "current_spend": r["annual_bottle_spend"],
                },
                {
                    level: r[level],
                    "component": "cap",
                    "required_qty": r["annual_cap_resin_kg"],
                    "current_spend": r["annual_cap_spend"],
                },
                {
                    level: r[level],
                    "component": "label",
                    "required_qty": r["annual_labels_units"],
                    "current_spend": r["annual_label_spend"],
                },
                {
                    level: r[level],
                    "component": "shrink",
                    "required_qty": r["annual_shrink_bundles_units"],
                    "current_spend": r["annual_shrink_spend"],
                },
                {
                    level: r[level],
                    "component": "carton",
                    "required_qty": r["annual_cartons_units"],
                    "current_spend": r["annual_carton_spend"],
                },
                {
                    level: r[level],
                    "component": "pallet",
                    "required_qty": r["annual_pallets_units"],
                    "current_spend": r["annual_pallet_spend"],
                },
            ]
        )

    if not comp_requirements:
        return pd.DataFrame(
            columns=[
                level,
                "component",
                "recommended_vendor",
                "incoterm",
                "payment_terms",
                "moq",
                "required_qty",
                "landed_cost_per_uom",
                "recommended_annual_landed_spend",
                "current_annual_component_spend",
                "annual_savings_vs_current",
            ]
        )

    req_df = (
        pd.DataFrame(comp_requirements)
        .groupby([level, "component"], as_index=False)
        .sum()
    )

    output = []
    for _, req in req_df.iterrows():
        # Prefer quotes for same level and component
        eligible = q[
            (q.get(level, None) == req[level])
            & (q["component"] == req["component"])
            & (q["moq"] <= req["required_qty"])
        ]

        # If none, relax to any plant in same component with MOQ fit
        if eligible.empty:
            eligible = q[
                (q["component"] == req["component"])
                & (q["moq"] <= req["required_qty"])
            ]

        # If still none, any vendor for that component
        if eligible.empty:
            eligible = q[q["component"] == req["component"]]

        if eligible.empty:
            continue

        best = eligible.sort_values(
            ["landed_cost_per_uom", "weighted_score"],
            ascending=[True, False],
        ).iloc[0]

        recommended_spend = req["required_qty"] * best["landed_cost_per_uom"]

        output.append(
            {
                level: req[level],
                "component": req["component"],
                "recommended_vendor": best["vendor_name"],
                "incoterm": best["incoterm"],
                "payment_terms": best["payment_terms"],
                "moq": best["moq"],
                "required_qty": round(req["required_qty"], 2),
                "landed_cost_per_uom": round(
                    best["landed_cost_per_uom"], 4
                ),
                "recommended_annual_landed_spend": round(
                    recommended_spend, 2
                ),
                "current_annual_component_spend": round(
                    req["current_spend"], 2
                ),
                "annual_savings_vs_current": round(
                    req["current_spend"] - recommended_spend, 2
                ),
            }
        )

    return pd.DataFrame(output)
