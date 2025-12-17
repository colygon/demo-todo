# -*- coding: utf-8 -*-
# Copyright 2024-2025 Streamlit Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
To-do List App with CrewAI Enhancement

This is an enhanced version of the original Streamlit to-do app that includes
three CrewAI agents for intelligent task management:
1. Task Analyzer - Analyzes and categorizes tasks
2. Task Prioritizer - Prioritizes tasks based on importance
3. Task Optimizer - Suggests optimizations and improvements
"""

import streamlit as st
from dataclasses import dataclass, field
import uuid
import os

# Import CrewAI agents
from crew_agents import analyze_todos, get_smart_suggestion

st.set_page_config(page_title="To-do list (CrewAI Enhanced)", page_icon=":robot_face:")

# Declare alias for st.session_state, just for convenience.
state = st.session_state


@dataclass
class Todo:
    text: str
    is_done = False
    uid: uuid.UUID = field(default_factory=uuid.uuid4)


if "todos" not in state:
    state.todos = [
        Todo(text="Buy milk"),
        Todo(text="Wash dishes"),
        Todo(text="Write a novel"),
    ]

if "crew_analysis" not in state:
    state.crew_analysis = None


def remove_todo(i):
    state.todos.pop(i)
    # Clear analysis when tasks change
    state.crew_analysis = None


def add_todo():
    state.todos.append(Todo(text=state.new_item_text))
    state.new_item_text = ""
    # Clear analysis when tasks change
    state.crew_analysis = None


def check_todo(i, new_value):
    state.todos[i].is_done = new_value


def delete_all_checked():
    state.todos = [t for t in state.todos if not t.is_done]
    # Clear analysis when tasks change
    state.crew_analysis = None


def run_crew_analysis():
    """Run CrewAI analysis on current todos."""
    with st.spinner("AI agents are analyzing your tasks..."):
        state.crew_analysis = analyze_todos(state.todos)


# Header with tabs
with st.container(horizontal_alignment="center"):
    st.title(
        ":robot_face: AI-Powered To-do List",
        width="content",
        anchor=False,
    )
    st.caption("Enhanced with CrewAI Task Management Agents")

# Create tabs
tab1, tab2 = st.tabs(["To-Do List", "AI Analysis"])

# Tab 1: Original To-Do List
with tab1:
    with st.form(key="new_item_form", border=False):
        with st.container(
            horizontal=True,
            vertical_alignment="bottom",
        ):
            st.text_input(
                "New item",
                label_visibility="collapsed",
                placeholder="Add to-do item",
                key="new_item_text",
            )

            st.form_submit_button(
                "Add",
                icon=":material/add:",
                on_click=add_todo,
            )

    if state.todos:
        with st.container(gap=None, border=True):
            for i, todo in enumerate(state.todos):
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.checkbox(
                        todo.text,
                        value=todo.is_done,
                        width="stretch",
                        on_change=check_todo,
                        args=[i, not todo.is_done],
                        key=f"todo-chk-{todo.uid}",
                    )
                    st.button(
                        ":material/delete:",
                        type="tertiary",
                        on_click=remove_todo,
                        args=[i],
                        key=f"delete_{i}",
                    )

        with st.container(horizontal=True, horizontal_alignment="center"):
            st.button(
                ":small[Delete all checked]",
                icon=":material/delete_forever:",
                type="tertiary",
                on_click=delete_all_checked,
            )

    else:
        st.info("No to-do items. Go fly a kite! :material/family_link:")

# Tab 2: AI Analysis
with tab2:
    st.subheader("AI-Powered Task Analysis")

    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        st.warning(
            "Please set your OPENAI_API_KEY environment variable to use AI-powered task analysis.",
            icon=":material/key:"
        )
        st.info(
            "You can set it by running:\n```bash\nexport OPENAI_API_KEY='your-api-key-here'\n```"
        )
    else:
        if not state.todos:
            st.info("Add some tasks to get AI-powered analysis!", icon=":material/lightbulb:")
        else:
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("Analyze Tasks", type="primary", use_container_width=True):
                    run_crew_analysis()

            with col2:
                st.caption(f"Analyzing {len(state.todos)} task(s) using 3 AI agents")

            # Display analysis results
            if state.crew_analysis:
                if "error" in state.crew_analysis and state.crew_analysis.get("analysis") == "Please set OPENAI_API_KEY to use AI-powered task analysis.":
                    st.error(state.crew_analysis["analysis"], icon=":material/key:")
                elif "error" in state.crew_analysis:
                    st.error(state.crew_analysis["error"], icon=":material/error:")
                else:
                    # Task Analysis
                    with st.expander(":material/analytics: Task Analysis", expanded=True):
                        st.write(state.crew_analysis.get("analysis", "No analysis available"))

                    # Task Prioritization
                    with st.expander(":material/priority_high: Task Prioritization", expanded=True):
                        st.write(state.crew_analysis.get("prioritization", "No prioritization available"))

                    # Task Optimization
                    with st.expander(":material/tips_and_updates: Task Optimization", expanded=True):
                        st.write(state.crew_analysis.get("optimization", "No optimization available"))

    # Agent Information
    with st.expander(":material/info: About the AI Agents"):
        st.markdown("""
        This app uses three specialized CrewAI agents:

        1. **Task Analyzer Agent**
           - Analyzes and categorizes your tasks
           - Estimates effort level for each task
           - Identifies task types (personal, work, creative, etc.)

        2. **Task Prioritizer Agent**
           - Prioritizes tasks based on importance and urgency
           - Uses productivity frameworks like the Eisenhower Matrix
           - Suggests optimal task ordering

        3. **Task Optimizer Agent**
           - Suggests ways to complete tasks more efficiently
           - Breaks down complex tasks into manageable steps
           - Recommends tools and strategies

        **Note**: Requires an OpenAI API key to function.
        """)
