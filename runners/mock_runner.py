from __future__ import annotations

from typing import Dict


def run(prompt: str, case_id: str) -> str:
    """
    Mock "LLM" runner for offline testing.

    Why this exists:
    - Lets you build and demonstrate the regression framework without paid APIs.
    - Later you can swap in a real runner (Claude/OpenAI/local model) with the same interface.

    This mock returns deterministic outputs based on case_id so tests are stable.
    """
    if case_id == "welcome_email_v1":
        return (
            "Subject: Welcome to FocusForge!\n\n"
            "Hi there,\n\n"
            "Thanks for joining FocusForge — we're excited to help you stay organized and get more done.\n"
            "To get started, create your first project and add a few tasks you want to tackle this week.\n\n"
            "If you have any questions, just reply to this email.\n\n"
            "Call to action: Please set up your first project now and add your next 3 tasks.\n"
            "— The FocusForge Team\n"
        )

    if case_id == "bug_report_summary_v1":
        return (
            "Steps to Reproduce:\n"
            "1) Open the app\n"
            "2) Click New\n"
            "3) Leave the Title field empty\n"
            "4) Click Save\n\n"
            "Expected Result:\n"
            "The app should show a validation message and prevent saving.\n\n"
            "Actual Result:\n"
            "The app crashes immediately after clicking Save.\n"
        )

    # Default fallback: echo-ish
    return f"(mock) Output for case {case_id}:\n\n{prompt}"

