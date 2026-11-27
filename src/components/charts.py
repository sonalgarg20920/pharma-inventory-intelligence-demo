import plotly.express as px
import pandas as pd
import streamlit as st


def aging_donut(aging_summary: dict):

    df = pd.DataFrame({
        "Bucket": [
            "0-30 Days",
            "30-60 Days",
            "60-90 Days",
            "90-120 Days",
            ">120 Days"
        ],
        "Outstanding": [
            aging_summary["0_30"],
            aging_summary["30_60"],
            aging_summary["60_90"],
            aging_summary["90_120"],
            aging_summary["gt_120"]
        ]
    })

    fig = px.pie(
        df,
        values="Outstanding",
        names="Bucket",
        hole=0.60
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    fig.update_layout(
        margin=dict(l=10, r=10, t=20, b=10),
        legend_title="",
        height=420
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

def locality_bar(locality_df, top_n=10):

        chart_df = (
            locality_df
            .head(top_n)
            .copy()
        )

        fig = px.bar(
            chart_df,
            x="outstanding",
            y="locality",
            orientation="h",
            text="outstanding"
        )

        fig.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside"
        )

        fig.update_layout(
            yaxis=dict(categoryorder="total ascending"),
            xaxis_title="Outstanding",
            yaxis_title="",
            height=420,
            margin=dict(l=10, r=10, t=20, b=10),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )