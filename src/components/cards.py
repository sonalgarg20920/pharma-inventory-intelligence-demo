import streamlit as st


def kpi_card(title, value, icon):

    with st.container(border=True):

        c1, c2 = st.columns([1,4])

        with c1:
            st.markdown(
                f"<h1 style='text-align:center'>{icon}</h1>",
                unsafe_allow_html=True,
            )

        with c2:

            st.caption(title)

            st.markdown(
                f"""
                <div style="font-size:28px;
                            font-weight:700;
                            margin-top:-10px;">
                    {value}
                </div>
                """,
                unsafe_allow_html=True,
            )