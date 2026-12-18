"""Session-only worksheet access, independent of site-wide debug mode."""
import hmac
import os
import time

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


SECRET = "WORKSHEET_AUTHOR_PASSWORD"
EXPIRES = "_worksheet_author_expires"
PASSWORD = "_worksheet_author_password"
RETRY = "_worksheet_author_retry"


def _password():
    value = os.environ.get(SECRET)
    if value is None:
        try:
            value = st.secrets.get(SECRET)
        except StreamlitSecretNotFoundError:
            return None
    return value if isinstance(value, str) and value.strip() else None


def unlocked():
    return time.monotonic() < st.session_state.get(EXPIRES, 0)


def _unlock():
    entered = st.session_state.pop(PASSWORD, "")
    now = time.monotonic()
    if now < st.session_state.get(RETRY, 0):
        return
    password = _password()
    if password and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state[EXPIRES] = now + 3600
        st.session_state.pop(RETRY, None)
    else:
        st.session_state[RETRY] = now + 5


@st.fragment(run_every="30s")
def _author_status():
    if not unlocked():
        st.rerun()
    st.caption("Worksheet author mode is on for this session.")
    if st.button("Turn off author mode", key="worksheet_author_lock"):
        st.session_state.pop(EXPIRES, None)
        st.rerun()


def render_author_access():
    if unlocked():
        _author_status()
    elif st.query_params.get("author") == "1":
        if not _password():
            st.caption("Worksheet author access is not configured.")
            return
        with st.form("worksheet_author_login", clear_on_submit=True):
            st.text_input("Worksheet author password", type="password", key=PASSWORD, max_chars=256)
            st.form_submit_button("Unlock author mode", on_click=_unlock)
        if time.monotonic() < st.session_state.get(RETRY, 0):
            st.error("Couldn't unlock. Wait five seconds and try again.")
