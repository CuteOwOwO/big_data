from __future__ import annotations

from typing import Iterable

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


BAR_COLOR = "#0F766E"
CAPITAL_COLOR = "#D97706"
GRID_COLOR = "#E5E7EB"


def _has_columns(frame: pd.DataFrame, columns: Iterable[str]) -> bool:
    return not frame.empty and set(columns).issubset(frame.columns)


def make_horizontal_bar_chart(
    frame: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    x_label: str,
    y_label: str,
    hover_value_label: str,
    top_n: int = 15,
    color: str = BAR_COLOR,
) -> go.Figure | None:
    if not _has_columns(frame, [x_col, y_col]):
        return None

    plot_frame = frame[[x_col, y_col]].copy()
    plot_frame[x_col] = pd.to_numeric(plot_frame[x_col], errors="coerce")
    plot_frame[y_col] = plot_frame[y_col].fillna("Unknown").astype(str)
    plot_frame = plot_frame.dropna(subset=[x_col])
    plot_frame = (
        plot_frame.sort_values([x_col, y_col], ascending=[False, True])
        .head(max(1, top_n))
        .sort_values([x_col, y_col], ascending=[True, False])
    )
    if plot_frame.empty:
        return None

    fig = px.bar(
        plot_frame,
        x=x_col,
        y=y_col,
        orientation="h",
        title=title,
        labels={x_col: x_label, y_col: y_label},
        text=x_col,
        template="plotly_white",
    )
    fig.update_traces(
        marker_color=color,
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            f"<b>%{{y}}</b><br>{hover_value_label}: %{{x:,.0f}}<extra></extra>"
        ),
    )
    fig.update_layout(
        height=max(420, 34 * len(plot_frame) + 150),
        margin=dict(l=20, r=70, t=75, b=45),
        showlegend=False,
        title=dict(x=0.01, xanchor="left", font=dict(size=20)),
        font=dict(family="Arial, sans-serif", size=13, color="#1F2937"),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(
        title=x_label,
        showgrid=True,
        gridcolor=GRID_COLOR,
        zeroline=False,
        tickformat=",d",
        rangemode="tozero",
    )
    fig.update_yaxes(title=None, automargin=True)
    return fig


def make_capital_distribution_chart(
    frame: pd.DataFrame,
    title: str = "Capital distribution",
) -> go.Figure | None:
    required = ["capital_range", "business_count"]
    if not _has_columns(frame, required):
        return None

    plot_frame = frame[required].copy()
    plot_frame["capital_range"] = plot_frame["capital_range"].astype(str)
    plot_frame["business_count"] = pd.to_numeric(
        plot_frame["business_count"], errors="coerce"
    )
    plot_frame = plot_frame.dropna(subset=["business_count"])
    if plot_frame.empty:
        return None

    fig = px.bar(
        plot_frame,
        x="capital_range",
        y="business_count",
        title=title,
        labels={
            "capital_range": "Registered capital range",
            "business_count": "Number of businesses",
        },
        text="business_count",
        template="plotly_white",
    )
    fig.update_traces(
        marker_color=CAPITAL_COLOR,
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{x}</b><br>Businesses: %{y:,.0f}<extra></extra>"
        ),
    )
    fig.update_layout(
        height=470,
        margin=dict(l=20, r=40, t=75, b=100),
        showlegend=False,
        title=dict(x=0.01, xanchor="left", font=dict(size=20)),
        font=dict(family="Arial, sans-serif", size=13, color="#1F2937"),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(
        title="Registered capital range",
        tickangle=-25,
        showgrid=False,
        automargin=True,
    )
    fig.update_yaxes(
        title="Number of businesses",
        showgrid=True,
        gridcolor=GRID_COLOR,
        zeroline=False,
        tickformat=",d",
        rangemode="tozero",
    )
    return fig
