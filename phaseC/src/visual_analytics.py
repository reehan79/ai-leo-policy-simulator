"""Phase C6: publication-style static figures (matplotlib only, non-operational research visuals)."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Mapping

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ai_model_metrics import select_best_model

EARTH_RADIUS_KM = 6378.137


def _va(config: Mapping[str, Any]) -> dict[str, Any]:
    return dict(config.get("visual_analytics") or {})


def _figure_format_dpi(config: Mapping[str, Any]) -> tuple[str, int]:
    va = _va(config)
    fmt = str(va.get("figure_format", "pdf")).lstrip(".")
    dpi = int(va.get("figure_dpi", 300))
    return fmt, dpi


def _savefig(path: Any, fmt: str, dpi: int) -> None:
    plt.savefig(path, format=fmt, dpi=dpi, bbox_inches="tight")
    plt.close()


def _empty_message_figure(title: str, msg: str, output_path: Any, config: Mapping[str, Any]) -> None:
    fmt, dpi = _figure_format_dpi(config)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.text(0.5, 0.5, msg, ha="center", va="center", fontsize=12)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def plot_orbit_projection(
    states_df: pd.DataFrame,
    population_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    va = _va(config)
    max_pts = int(va.get("max_orbit_points", 5000))
    step_spec = va.get("orbit_projection_step_index", "last")

    if states_df is None or states_df.empty:
        _empty_message_figure(
            "SGP4 Propagated LEO Population Snapshot (non-operational)",
            "No data available",
            output_path,
            config,
        )
        return

    sdf = states_df.copy()
    if step_spec == "last" or step_spec is None:
        last_step = int(sdf["step_index"].max())
        sdf = sdf[sdf["step_index"] == last_step]
    else:
        try:
            idx = int(step_spec)
            sdf = sdf[sdf["step_index"] == idx]
        except (TypeError, ValueError):
            sdf = sdf[sdf["step_index"] == int(sdf["step_index"].max())]

    if sdf.empty:
        _empty_message_figure(
            "SGP4 Propagated LEO Population Snapshot (non-operational)",
            "No data available",
            output_path,
            config,
        )
        return

    if "operator" not in sdf.columns and population_df is not None and not population_df.empty:
        if "satellite_id" in sdf.columns and "satellite_id" in population_df.columns:
            pop_op = population_df[["satellite_id", "operator"]].drop_duplicates(subset=["satellite_id"])
            sdf = sdf.merge(pop_op, on="satellite_id", how="left")

    if len(sdf) > max_pts:
        sdf = sdf.sample(n=max_pts, random_state=0)

    fig, ax = plt.subplots(figsize=(7, 7))
    theta = np.linspace(0, 2 * np.pi, 256)
    ax.plot(EARTH_RADIUS_KM * np.cos(theta), EARTH_RADIUS_KM * np.sin(theta), color="0.35", lw=1.0)

    if "operator" in sdf.columns and sdf["operator"].notna().any():
        for op, sub in sdf.groupby("operator", sort=True):
            ax.scatter(
                sub["x_km"],
                sub["y_km"],
                s=8,
                alpha=0.65,
                label=str(op),
            )
        ax.legend(loc="upper right", fontsize=8, framealpha=0.9)
    else:
        ax.scatter(sdf["x_km"], sdf["y_km"], s=8, alpha=0.65, color="C0")

    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x position (km)", fontsize=10)
    ax.set_ylabel("y position (km)", fontsize=10)
    ax.set_title(
        "SGP4 Propagated LEO Population Snapshot\n"
        "(research simulation — not operational SSA)",
        fontsize=11,
    )
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def plot_conjunction_network(
    events_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    va = _va(config)
    max_edges = int(va.get("max_conjunction_edges", 500))

    if events_df is None or events_df.empty:
        _empty_message_figure(
            "Operator-Level Conjunction Candidate Network",
            "No data available",
            output_path,
            config,
        )
        return

    if "operator_1" not in events_df.columns or "operator_2" not in events_df.columns:
        _empty_message_figure(
            "Operator-Level Conjunction Candidate Network",
            "No data available",
            output_path,
            config,
        )
        return

    counts: Counter[tuple[str, str]] = Counter()
    for _, r in events_df.iterrows():
        a, b = str(r["operator_1"]), str(r["operator_2"])
        if a > b:
            a, b = b, a
        counts[(a, b)] += 1

    if not counts:
        _empty_message_figure(
            "Operator-Level Conjunction Candidate Network",
            "No data available",
            output_path,
            config,
        )
        return

    pairs = sorted(counts.items(), key=lambda x: -x[1])[:max_edges]

    try:
        import networkx as nx  # noqa: WPS433
    except ImportError:
        nx = None  # type: ignore[assignment]

    if nx is not None:
        g = nx.Graph()
        for (a, b), w in pairs:
            g.add_edge(a, b, weight=w)
        fig, ax = plt.subplots(figsize=(8, 8))
        pos = nx.spring_layout(g, seed=42, weight="weight")
        weights = [g[u][v]["weight"] for u, v in g.edges()]
        wmax = max(weights) if weights else 1.0
        widths = [1.0 + 4.0 * (w / wmax) for w in weights]
        nx.draw_networkx_nodes(g, pos, ax=ax, node_color="0.85", node_size=900, edgecolors="0.3")
        nx.draw_networkx_labels(g, pos, ax=ax, font_size=9)
        nx.draw_networkx_edges(g, pos, ax=ax, width=widths, alpha=0.7, edge_color="0.4")
        edge_labels = {(u, v): str(g[u][v]["weight"]) for u, v in g.edges()}
        nx.draw_networkx_edge_labels(g, pos, edge_labels=edge_labels, ax=ax, font_size=7)
        ax.set_title(
            "Operator-Level Conjunction Candidate Network\n"
            "(screening candidates — not operational warnings)",
            fontsize=11,
        )
        ax.axis("off")
        fig.tight_layout()
        _savefig(output_path, fmt, dpi)
        return

    # Fallback: bar chart of operator pairs
    labels = [f"{a}–{b}" for (a, b), _ in pairs[: min(25, len(pairs))]]
    vals = [c for _, c in pairs[: min(25, len(pairs))]]
    fig, ax = plt.subplots(figsize=(8, max(4, 0.25 * len(labels))))
    y = np.arange(len(labels))
    ax.barh(y, vals, color="C0", alpha=0.75)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Candidate event count", fontsize=10)
    ax.set_title(
        "Operator-Level Conjunction Candidate Network\n"
        "(screening candidates — not operational warnings)",
        fontsize=11,
    )
    ax.invert_yaxis()
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def plot_policy_regime_comparison(
    regime_summary_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    needed = {
        "regime",
        "n_unresolved_actions",
        "total_residual_risk_proxy",
        "total_coordination_load_proxy",
        "mean_mitigation_effectiveness",
    }
    if regime_summary_df is None or regime_summary_df.empty or not needed.issubset(
        set(regime_summary_df.columns)
    ):
        _empty_message_figure(
            "Policy Regime Comparison (simulated governance proxies)",
            "No data available",
            output_path,
            config,
        )
        return

    df = regime_summary_df.sort_values("regime")
    regimes = df["regime"].astype(str).tolist()
    x = np.arange(len(regimes))
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    metrics = [
        ("n_unresolved_actions", "Unresolved actions (count)"),
        ("total_residual_risk_proxy", "Total residual risk proxy"),
        ("total_coordination_load_proxy", "Total coordination load proxy"),
        ("mean_mitigation_effectiveness", "Mean mitigation effectiveness"),
    ]
    for ax, (col, ylab) in zip(axes.ravel(), metrics):
        ax.bar(x, df[col].astype(float), color=["C0", "C1", "C2"][: len(regimes)])
        ax.set_xticks(x)
        ax.set_xticklabels(regimes)
        ax.set_ylabel(ylab, fontsize=9)
        ax.grid(True, axis="y", alpha=0.25)
    fig.suptitle(
        "Policy Regime Comparison (R0 / R1 / R2 — non-operational simulation)",
        fontsize=12,
        y=1.02,
    )
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def plot_operator_burden_heatmap(
    operator_summary_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    if operator_summary_df is None or operator_summary_df.empty:
        _empty_message_figure(
            "Operator Burden by Governance Regime",
            "No data available",
            output_path,
            config,
        )
        return
    if not {"operator", "regime"}.issubset(operator_summary_df.columns):
        _empty_message_figure(
            "Operator Burden by Governance Regime",
            "No data available",
            output_path,
            config,
        )
        return

    value_col = "assigned_required_actions"
    if value_col not in operator_summary_df.columns:
        value_col = "burden_share" if "burden_share" in operator_summary_df.columns else None
    if value_col is None:
        _empty_message_figure(
            "Operator Burden by Governance Regime",
            "No data available",
            output_path,
            config,
        )
        return

    pivot = operator_summary_df.pivot_table(
        index="operator",
        columns="regime",
        values=value_col,
        aggfunc="sum",
    )
    if pivot.empty:
        _empty_message_figure(
            "Operator Burden by Governance Regime",
            "No data available",
            output_path,
            config,
        )
        return

    mat = pivot.fillna(0.0).to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(max(6, 1.2 * mat.shape[1]), max(4, 0.45 * mat.shape[0])))
    im = ax.imshow(mat, aspect="auto", cmap="viridis")
    ax.set_xticks(np.arange(pivot.shape[1]))
    ax.set_xticklabels([str(c) for c in pivot.columns], fontsize=9)
    ax.set_yticks(np.arange(pivot.shape[0]))
    ax.set_yticklabels([str(i) for i in pivot.index], fontsize=9)
    ax.set_xlabel("Regime", fontsize=10)
    ax.set_ylabel("Operator", fontsize=10)
    ax.set_title(
        "Operator Burden by Governance Regime\n"
        f"({value_col}; simulated — not operational)",
        fontsize=11,
    )
    fig.colorbar(im, ax=ax, shrink=0.6, label=value_col)
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def plot_ai_model_performance(
    scores_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    if scores_df is None or scores_df.empty:
        _empty_message_figure(
            "Bounded AI Triage Model Performance",
            "No data available",
            output_path,
            config,
        )
        return
    sdf = scores_df.copy()
    if "fit_ok" in sdf.columns:
        sdf = sdf[sdf["fit_ok"] == True]  # noqa: E712
    if sdf.empty or "f1" not in sdf.columns or "auprc" not in sdf.columns:
        _empty_message_figure(
            "Bounded AI Triage Model Performance",
            "No data available",
            output_path,
            config,
        )
        return

    sdf = sdf.dropna(subset=["f1", "auprc"], how="all")
    if sdf.empty:
        _empty_message_figure(
            "Bounded AI Triage Model Performance",
            "No data available",
            output_path,
            config,
        )
        return

    sdf["_label"] = sdf["experiment"].astype(str) + " / " + sdf["model"].astype(str)
    labels = sdf["_label"].tolist()
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(max(8, 0.35 * len(labels)), 5))
    ax.bar(x - w / 2, pd.to_numeric(sdf["f1"], errors="coerce"), width=w, label="F1", alpha=0.85)
    ax.bar(x + w / 2, pd.to_numeric(sdf["auprc"], errors="coerce"), width=w, label="AUPRC", alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=55, ha="right", fontsize=7)
    ax.set_ylabel("Score", fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.legend(loc="upper right")
    ax.grid(True, axis="y", alpha=0.25)
    ax.set_title(
        "Bounded AI Triage Model Performance\n"
        "(held-out test — research only)",
        fontsize=11,
    )
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)


def _pick_triage_predictions(
    predictions_sample_df: pd.DataFrame,
    scores_df: pd.DataFrame | None,
    best_model_summary: Mapping[str, Any] | None,
    primary_metric: str,
) -> pd.DataFrame:
    if predictions_sample_df is None or predictions_sample_df.empty:
        return pd.DataFrame()

    bo = None
    if best_model_summary:
        bo = best_model_summary.get("best_overall")
    if bo and "experiment" in bo and "model" in bo:
        sub = predictions_sample_df[
            (predictions_sample_df["experiment"].astype(str) == str(bo["experiment"]))
            & (predictions_sample_df["model"].astype(str) == str(bo["model"]))
        ]
        if not sub.empty:
            return sub

    if scores_df is not None and not scores_df.empty and "fit_ok" in scores_df.columns:
        valid = scores_df[scores_df["fit_ok"] == True].copy()  # noqa: E712
        if not valid.empty and primary_metric in valid.columns:
            sel = select_best_model(valid, primary_metric=primary_metric)
            bo2 = sel.get("best_overall")
            if bo2:
                sub = predictions_sample_df[
                    (predictions_sample_df["experiment"].astype(str) == str(bo2["experiment"]))
                    & (predictions_sample_df["model"].astype(str) == str(bo2["model"]))
                ]
                if not sub.empty:
                    return sub

    non_dummy = predictions_sample_df[
        ~predictions_sample_df["model"].astype(str).str.contains("Dummy", case=False, na=False)
    ]
    if not non_dummy.empty:
        return non_dummy

    return predictions_sample_df


def plot_ai_triage_priority(
    predictions_sample_df: pd.DataFrame,
    output_path: Any,
    config: Mapping[str, Any],
    scores_df: pd.DataFrame | None = None,
    best_model_summary: Mapping[str, Any] | None = None,
) -> None:
    fmt, dpi = _figure_format_dpi(config)
    va = _va(config)
    max_ev = int(va.get("max_triage_events", 50))
    at = config.get("ai_training") or {}
    primary_metric = str(at.get("primary_metric", "f1"))

    sub = _pick_triage_predictions(predictions_sample_df, scores_df, best_model_summary, primary_metric)
    if sub is None or sub.empty or "y_proba" not in sub.columns:
        _empty_message_figure(
            "AI-Prioritized Simulated Policy Events",
            "No data available",
            output_path,
            config,
        )
        return

    sub = sub.copy()
    sub["_p"] = pd.to_numeric(sub["y_proba"], errors="coerce")
    sub = sub.dropna(subset=["_p"]).sort_values("_p", ascending=False).head(max_ev)
    if sub.empty:
        _empty_message_figure(
            "AI-Prioritized Simulated Policy Events",
            "No data available",
            output_path,
            config,
        )
        return

    ylabels = []
    for i, r in sub.iterrows():
        eid = r.get("event_id", r.get("row_id", i))
        ylabels.append(str(eid)[:48])

    fig, ax = plt.subplots(figsize=(8, max(4, 0.22 * len(sub))))
    y = np.arange(len(sub))
    ax.barh(y, sub["_p"].to_numpy(), color="C0", alpha=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("Predicted unresolved-action probability", fontsize=10)
    ax.set_title(
        "AI-Prioritized Simulated Policy Events\n"
        "(non-operational research triage)",
        fontsize=11,
    )
    ax.set_xlim(0, 1.05)
    ax.grid(True, axis="x", alpha=0.25)
    fig.tight_layout()
    _savefig(output_path, fmt, dpi)
