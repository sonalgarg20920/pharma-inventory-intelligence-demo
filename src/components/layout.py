import streamlit as st


def section(title):

    container = st.container(border=True)

    with container:
        st.markdown(f"### {title}")

    return container


def page_title(title, icon):

    st.title(f"{icon} {title}")


def page_filters():

    return st.container(border=True)


def page_actions():

    return st.container(border=True)