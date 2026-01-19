"""
Multi-Agent Orchestrator using LangGraph

This is the "conductor" that coordinates all agents automatically:
- Manages state between agents
- Routes based on reviewer decisions
- Handles iterations and loops
- Provides clean interface to run the entire system

Think of it as the "operating system" for our agent team.
"""

import sys
import os
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from memory.agent_memory import memory
import config

# Import agents based on mode
if config.MOCK_MODE:
    from test_step4_mock import MockPlannerAgent
    
    class MockResearchAgent:
        def __init__(self):
            self.name = "Research"
        
        def conduct_research(self, session_id):
            research = """RESEARCH FINDINGS:
Key information gathered from various sources including web search results.
Comprehensive data covering all aspects of the query."""
            memory.store_agent_output(session_id, "research", research)
            return research
    
    class MockAnalystAgent:
        def __init__(self):
            self.name = "Analyst"
        
        def analyze(self, session_id):
            analysis = """ANALYSIS:
Synthesized insights from research findings.
Clear explanation with examples and applications.
CONCLUSION: Comprehensive answer to the user's query."""
            memory.store_agent_output(session_id, "analyst", analysis)
            return analysis
    
    from agents.reviewer import ReviewerAgent
    
    planner_class = MockPlannerAgent
    researcher_class = MockResearchAgent
    analyst_class = MockAnalystAgent
    reviewer_class = ReviewerAgent
else:
    from agents.planner import PlannerAgent
    from agents.researcher_enhanced import ResearchAgent
    from agents.analyst import AnalystAgent
    from agents.reviewer import ReviewerAgent
    
    planner_class = PlannerAgent
    researcher_class = ResearchAgent
    analyst_class = AnalystAgent
    reviewer_class = ReviewerAgent


# Define the state that flows through the graph
class AgentState(TypedDict):
    """
    State that is passed between agents in the workflow.
    
    Each agent reads from and writes to this state.
    """
    session_id: str
    user_query: str
    plan: str
    research: str
    analysis: str
    review_result: dict
    decision: str
    iteration: int
    final_output: str
    messages: list


class MultiAgentOrchestrator:
    """
    Orchestrates the multi-agent workflow using LangGraph.
    
    Workflow:
    1. Planner creates plan
    2. Researcher gathers information
    3. Analyst synthesizes insights
    4. Reviewer evaluates
    5. If APPROVE → END
    6. If NEEDS_IMPROVEMENT → back to Research (max iterations)
    """
    
    def __init__(self):
        self.planner = planner_class()
        self.researcher = researcher_class()
        self.analyst = analyst_class()
        self.reviewer = reviewer_class()
        
        # Build the workflow graph
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow."""
        
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes (each agent is a node)
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("researcher", self._researcher_node)
        workflow.add_node("analyst", self._analyst_node)
        workflow.add_node("reviewer", self._reviewer_node)
        workflow.add_node("finalize", self._finalize_node)
        
        # Set entry point
        workflow.set_entry_point("planner")
        
        # Add edges (connections between nodes)
        workflow.add_edge("planner", "researcher")
        workflow.add_edge("researcher", "analyst")
        workflow.add_edge("analyst", "reviewer")
        
        # Add conditional edge from reviewer
        workflow.add_conditional_edges(
            "reviewer",
            self._should_continue,
            {
                "continue": "researcher",  # Loop back for improvement
                "end": "finalize"  # Approved, move to finalize
            }
        )
        
        # Finalize leads to end
        workflow.add_edge("finalize", END)
        
        # Compile the graph
        return workflow.compile()
    
    # Node functions (what each node does)
    
    def _planner_node(self, state: AgentState) -> AgentState:
        """Planner agent node."""
        print("\n🤔 PLANNER AGENT")
        print("-" * 60)
        
        plan = self.planner.create_plan(state["user_query"], state["session_id"])
        state["plan"] = plan
        state["messages"].append(f"Planner: Created execution plan")
        
        return state
    
    def _researcher_node(self, state: AgentState) -> AgentState:
        """Researcher agent node."""
        print("\n🔍 RESEARCH AGENT")
        print("-" * 60)
        
        research = self.researcher.conduct_research(state["session_id"])
        state["research"] = research
        state["messages"].append(f"Researcher: Gathered information (iteration {state['iteration']})")
        
        return state
    
    def _analyst_node(self, state: AgentState) -> AgentState:
        """Analyst agent node."""
        print("\n📊 ANALYST AGENT")
        print("-" * 60)
        
        analysis = self.analyst.analyze(state["session_id"])
        state["analysis"] = analysis
        state["messages"].append(f"Analyst: Synthesized insights (iteration {state['iteration']})")
        
        return state
    
    def _reviewer_node(self, state: AgentState) -> AgentState:
        """Reviewer agent node."""
        print("\n✅ REVIEWER AGENT")
        print("-" * 60)
        
        review_result = self.reviewer.review(state["session_id"])
        state["review_result"] = review_result
        state["decision"] = review_result["decision"]
        state["iteration"] = review_result["iteration"]
        state["messages"].append(f"Reviewer: {review_result['decision']} (score: {review_result['score']}/10)")
        
        return state
    
    def _finalize_node(self, state: AgentState) -> AgentState:
        """Finalize the output."""
        print("\n✨ FINALIZING OUTPUT")
        print("-" * 60)
        
        # Get the final analysis as output
        final_output = state["analysis"]
        
        # Store in memory
        memory.set_final_output(state["session_id"], final_output)
        
        state["final_output"] = final_output
        state["messages"].append("System: Output finalized and ready for user")
        
        print("✅ Workflow complete!")
        
        return state
    
    def _should_continue(self, state: AgentState) -> Literal["continue", "end"]:
        """
        Decide whether to continue iterating or end.
        
        Returns:
            "continue" if needs improvement and under max iterations
            "end" if approved or max iterations reached
        """
        if state["decision"] == "APPROVE":
            return "end"
        elif state["iteration"] >= config.MAX_ITERATIONS:
            print(f"\n⚠️ Max iterations ({config.MAX_ITERATIONS}) reached. Proceeding to finalize.")
            return "end"
        else:
            print(f"\n🔄 Needs improvement. Starting iteration {state['iteration'] + 1}...")
            return "continue"
    
    def run(self, user_query: str) -> dict:
        """
        Run the complete multi-agent workflow.
        
        Args:
            user_query (str): The user's question
        
        Returns:
            dict: Final state with output and metadata
        """
        print("=" * 60)
        print("🚀 STARTING MULTI-AGENT WORKFLOW")
        print("=" * 60)
        print(f"Query: {user_query}")
        
        # Create session
        session_id = memory.create_session(user_query)
        print(f"Session ID: {session_id}")
        
        # Initialize state
        initial_state = AgentState(
            session_id=session_id,
            user_query=user_query,
            plan="",
            research="",
            analysis="",
            review_result={},
            decision="",
            iteration=0,
            final_output="",
            messages=[]
        )
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        print("\n" + "=" * 60)
        print("🎉 WORKFLOW COMPLETE")
        print("=" * 60)
        print(f"Total iterations: {final_state['iteration']}")
        print(f"Decision: {final_state['decision']}")
        print(f"Messages: {len(final_state['messages'])}")
        
        return final_state


# Create global orchestrator instance
orchestrator = MultiAgentOrchestrator()


if __name__ == "__main__":
    """Demo: Run the complete orchestrated workflow"""
    print("=" * 60)
    print("Multi-Agent Orchestrator Demo")
    print("=" * 60)
    
    if config.MOCK_MODE:
        print("\n🎭 Running in MOCK MODE\n")
    
    # Test query
    test_query = "What is blockchain technology and how does it work?"
    
    print(f"Testing orchestrator with query:")
    print(f'"{test_query}"')
    print()
    
    # Run the workflow
    result = orchestrator.run(test_query)
    
    # Display results
    print("\n" + "=" * 60)
    print("📋 FINAL OUTPUT")
    print("=" * 60)
    print(result["final_output"][:500] + "..." if len(result["final_output"]) > 500 else result["final_output"])
    
    print("\n" + "=" * 60)
    print("📊 WORKFLOW SUMMARY")
    print("=" * 60)
    print(f"Session ID: {result['session_id']}")
    print(f"Iterations: {result['iteration']}")
    print(f"Final Decision: {result['decision']}")
    
    print("\n🔄 Workflow Steps:")
    for i, msg in enumerate(result['messages'], 1):
        print(f"   {i}. {msg}")
    
    print("\n✅ Orchestrator is working!")
    print("🎯 Now you can run the entire system with a single command!")
