"""
CLI runner for the Multi-Agent Research Assistant with LangGraph.
Allows running research queries, human-in-the-loop analyst feedback, and report generation from the terminal.
"""

import argparse
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Verify API Keys
if not os.getenv("OPENAI_API_KEY"):
    print("[ERROR] OPENAI_API_KEY is not set in environment or .env file.")
    print("Please set your API key in .env or run: export OPENAI_API_KEY='your-key'")
    sys.exit(1)

if not os.getenv("TAVILY_API_KEY"):
    print("[WARNING] TAVILY_API_KEY is not set. Web search retrieval will fail if needed.")

from langgraph.checkpoint.memory import MemorySaver
from src.research_assistant import builder

def run_research(topic: str, max_analysts: int = 3, output_file: str = "report.md"):
    print("\n" + "=" * 80)
    print(f" LangGraph Multi-Agent Research Assistant")
    print(f" Research Topic: {topic}")
    print(f" Number of Analysts: {max_analysts}")
    print("=" * 80 + "\n")

    # Compile with memory checkpointer for human-in-the-loop support
    memory = MemorySaver()
    graph = builder.compile(checkpointer=memory, interrupt_before=["human_feedback"])

    thread_config = {"configurable": {"thread_id": "cli-research-session-1"}}

    # Initial state
    initial_input = {
        "topic": topic,
        "max_analysts": max_analysts,
        "human_analyst_feedback": "",
        "sections": []
    }

    print("[1/3] Generating diverse analyst personas...")
    for event in graph.stream(initial_input, thread_config, stream_mode="values"):
        if "analysts" in event and event["analysts"]:
            analysts = event["analysts"]

    current_state = graph.get_state(thread_config)
    analysts = current_state.values.get("analysts", [])

    print(f"\nGenerated {len(analysts)} Analyst Personas:")
    print("-" * 60)
    for i, a in enumerate(analysts, 1):
        print(f"[{i}] {a.name} ({a.affiliation}) - {a.role}")
        print(f"    Focus: {a.description}\n")

    # Human-in-the-loop step
    print("-" * 60)
    user_decision = input("Do you approve these analysts? ([y]/n or enter editorial feedback): ").strip()
    
    if user_decision.lower() in ["", "y", "yes", "approve"]:
        feedback = "approve"
        print("\n[Approved] Proceeding to parallel expert interviews & research...")
    else:
        feedback = user_decision
        print(f"\n[Feedback provided] Updating state with: '{feedback}' and regenerating personas...")

    # Update state with feedback and continue
    graph.update_state(thread_config, {"human_analyst_feedback": feedback}, as_node="human_feedback")

    print("\n[2/3] Conducting parallel multi-turn interviews with Web & Wikipedia retrieval...")
    print("This may take 1-2 minutes depending on LLM response time...\n")

    final_report = None
    for event in graph.stream(None, thread_config, stream_mode="values"):
        if "final_report" in event and event["final_report"]:
            final_report = event["final_report"]

    print("[3/3] Report synthesis complete!\n")
    print("=" * 80)
    print(" FINAL RESEARCH REPORT")
    print("=" * 80 + "\n")
    print(final_report)
    print("\n" + "=" * 80)

    if output_file and final_report:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(final_report)
        print(f"\n[Saved] Report successfully saved to: {output_file}\n")

def main():
    parser = argparse.ArgumentParser(
        description="Run the LangGraph Multi-Agent Research Assistant from the command line."
    )
    parser.add_argument(
        "--topic",
        "-t",
        type=str,
        default="State of Agentic AI and Autonomous LLM Workflows in 2026",
        help="The topic you want the AI research team to investigate.",
    )
    parser.add_argument(
        "--max-analysts",
        "-a",
        type=int,
        default=3,
        help="Number of analyst personas to generate (default: 3).",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="research_report.md",
        help="Path to save the generated Markdown report (default: research_report.md).",
    )

    args = parser.parse_args()
    run_research(topic=args.topic, max_analysts=args.max_analysts, output_file=args.output)

if __name__ == "__main__":
    main()
