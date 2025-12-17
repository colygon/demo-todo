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
CrewAI Task Management Agents

This module defines three specialized agents for task management:
1. Task Analyzer Agent - Analyzes and categorizes tasks
2. Task Prioritizer Agent - Prioritizes tasks based on importance and urgency
3. Task Optimizer Agent - Suggests optimizations and improvements
"""

from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
import os


def get_llm():
    """Get the LLM instance for the agents."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")

    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=api_key
    )


def create_task_analyzer_agent(llm):
    """
    Agent 1: Task Analyzer
    Analyzes tasks and provides insights about their nature and category.
    """
    return Agent(
        role="Task Analyzer",
        goal="Analyze to-do items and provide insights about their nature, category, and estimated effort",
        backstory=(
            "You are an expert at understanding and categorizing tasks. "
            "You can quickly identify the type of task (personal, work, creative, maintenance) "
            "and estimate the effort required to complete it."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )


def create_task_prioritizer_agent(llm):
    """
    Agent 2: Task Prioritizer
    Prioritizes tasks based on importance and urgency.
    """
    return Agent(
        role="Task Prioritizer",
        goal="Prioritize to-do items based on importance, urgency, and dependencies",
        backstory=(
            "You are a productivity expert who excels at prioritizing tasks. "
            "You understand the Eisenhower Matrix and can quickly determine "
            "what should be done first, what can be scheduled, delegated, or eliminated."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )


def create_task_optimizer_agent(llm):
    """
    Agent 3: Task Optimizer
    Suggests optimizations and improvements for task completion.
    """
    return Agent(
        role="Task Optimizer",
        goal="Suggest optimizations, break down complex tasks, and recommend efficient approaches",
        backstory=(
            "You are a process optimization specialist who loves finding better ways to do things. "
            "You can break down large tasks into manageable steps and suggest time-saving "
            "strategies and tools that can help complete tasks more efficiently."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )


def analyze_todos(todos_list):
    """
    Analyze a list of to-do items using all three agents.

    Args:
        todos_list: List of Todo objects

    Returns:
        dict: Analysis results from all three agents
    """
    if not todos_list:
        return {
            "analysis": "No tasks to analyze.",
            "prioritization": "No tasks to prioritize.",
            "optimization": "No tasks to optimize."
        }

    try:
        llm = get_llm()

        # Create agents
        analyzer = create_task_analyzer_agent(llm)
        prioritizer = create_task_prioritizer_agent(llm)
        optimizer = create_task_optimizer_agent(llm)

        # Prepare task list text
        tasks_text = "\n".join([f"- {todo.text}" for todo in todos_list])

        # Create tasks for each agent
        analyze_task = Task(
            description=f"Analyze these to-do items and categorize them:\n{tasks_text}",
            agent=analyzer,
            expected_output="A brief analysis of each task including its category and estimated effort level (low/medium/high)"
        )

        prioritize_task = Task(
            description=f"Prioritize these to-do items from most to least important:\n{tasks_text}",
            agent=prioritizer,
            expected_output="A prioritized list with brief reasoning for the priority order"
        )

        optimize_task = Task(
            description=f"Suggest optimizations for completing these to-do items:\n{tasks_text}",
            agent=optimizer,
            expected_output="Practical suggestions for completing tasks more efficiently, including breaking down complex tasks"
        )

        # Create and run crew
        crew = Crew(
            agents=[analyzer, prioritizer, optimizer],
            tasks=[analyze_task, prioritize_task, optimize_task],
            verbose=False
        )

        result = crew.kickoff()

        # Parse results
        task_results = result.tasks_output if hasattr(result, 'tasks_output') else []

        return {
            "analysis": task_results[0].raw if len(task_results) > 0 else "Analysis not available",
            "prioritization": task_results[1].raw if len(task_results) > 1 else "Prioritization not available",
            "optimization": task_results[2].raw if len(task_results) > 2 else "Optimization not available"
        }

    except ValueError as e:
        return {
            "error": str(e),
            "analysis": "Please set OPENAI_API_KEY to use AI-powered task analysis.",
            "prioritization": "",
            "optimization": ""
        }
    except Exception as e:
        return {
            "error": f"Error analyzing tasks: {str(e)}",
            "analysis": "An error occurred during analysis.",
            "prioritization": "",
            "optimization": ""
        }


def get_smart_suggestion(todo_text):
    """
    Get a smart suggestion for a single task using the optimizer agent.

    Args:
        todo_text: Text of a single to-do item

    Returns:
        str: Smart suggestion for the task
    """
    try:
        llm = get_llm()
        optimizer = create_task_optimizer_agent(llm)

        suggestion_task = Task(
            description=f"Provide a brief, actionable suggestion for this task: {todo_text}",
            agent=optimizer,
            expected_output="A single brief sentence with a practical tip for completing this task"
        )

        crew = Crew(
            agents=[optimizer],
            tasks=[suggestion_task],
            verbose=False
        )

        result = crew.kickoff()

        if hasattr(result, 'tasks_output') and result.tasks_output:
            return result.tasks_output[0].raw
        return "Break it down into smaller steps!"

    except:
        return "Break it down into smaller steps!"
