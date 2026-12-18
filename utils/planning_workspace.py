"""Optional scratch work for a single practice question, separate from scoring."""
import streamlit as st


@st.fragment
def render_planning_workspace(state, groups):
    if not groups:
        return
    with st.expander("Organizing help"):
        st.caption("Optional planning space. These notes are ungraded and clear with the next question.")
        for group, (caption, fields) in enumerate(groups):
            st.markdown(f"**{caption}**")
            for index, label in enumerate(fields):
                if index % 3 == 0:
                    columns = st.columns(min(3, len(fields) - index))
                columns[index % 3].text_input(
                    label, key=state.key(f"plan_{state.get('question_id')}_{group}_{index}"))
