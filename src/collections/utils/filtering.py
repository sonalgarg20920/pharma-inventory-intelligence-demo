import pandas as pd


def apply_collection_filters(df, filters):

    filtered = df.copy()

    if filters["locality"] != "All":

        filtered = filtered[
            filtered["locality"] == filters["locality"]
        ]

    if filters["customer"] != "All":

        filtered = filtered[
            filtered["account"] == filters["customer"]
        ]


    bucket = filters["bucket"]

    if bucket == "0-30":
        filtered = filtered[filtered["0_30"] > 0]

    elif bucket == "30-60":
        filtered = filtered[filtered["30_60"] > 0]

    elif bucket == "60-90":
        filtered = filtered[filtered["60_90"] > 0]

    elif bucket == "90-120":
        filtered = filtered[filtered["90_120"] > 0]

    elif bucket == ">120":
        filtered = filtered[filtered["gt_120"] > 0]

    return filtered