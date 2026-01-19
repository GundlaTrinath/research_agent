"""
Planner Agent - The Strategic Thinker

This agent's role:
1. Receives user query
2. Analyzes what information is needed
3. Creates a structured execution plan
4. Guides other agents on what to research/analyze

Think of it as the "project manager" of our agent team.
"""

import sys
sys.path.append('..')

from llm_utils import chat_with_llm
from memory.agent_memory import memory
from typing import Dict

class PlannerAgent:
    """
    The Planner Agent creates execution plans for user queries.
    
    Responsibilities:
    - Understand the user's question
    - Break it down into logical steps
    - Define what research is needed
    - Set clear objectives for other agents
    """
    
    def __init__(self):
        self.name = "Planner"
        self.temperature = 0.3  # Lower temperature for focused, logical planning
        
        # System prompt defines how this agent behaves
        self.system_prompt = """You are a strategic planning agent in a multi-agent AI system.

Your role:
- Analyze user queries carefully
- Break complex questions into clear, logical steps
- Create structured execution plans
- Define what information needs to be researched

Guidelines:
1. Create 3-5 concrete steps
2. Each step should be specific and actionable
3. Steps should flow logically
4. Focus on what needs to be researched or analyzed
5. Be concise but comprehensive

Output Format:
PLAN:
Step 1: [First action]
Step 2: [Second action]
Step 3: [Third action]
...

RESEARCH FOCUS:
- [Key topic 1]
- [Key topic 2]
- [Key topic 3]

EXPECTED OUTCOME:
[What the final answer should accomplish]"""
    
    def create_plan(self, user_query: str, session_id: str) -> str:
        """
        Create an execution plan for the user query.
        
        Args:
            user_query (str): The user's question
            session_id (str): Session identifier for memory storage
        
        Returns:
            str: The execution plan
        """
        print(f"🤔 {self.name} Agent: Analyzing query...")
        
        # Craft the message to the LLM
        user_message = f"""User Query: "{user_query}"

Create a clear execution plan to answer this query effectively."""
        
        # Get response from LLM
        plan = chat_with_llm(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=self.temperature
        )
        
        # Store in memory
        memory.store_agent_output(
            session_id=session_id,
            agent_name=self.name.lower(),
            output=plan,
            metadata={
                "query_analyzed": user_query,
                "agent_type": "planner"
            }
        )
        
        print(f"✅ {self.name} Agent: Plan created!")
        return plan
    
    def get_plan_summary(self, plan: str) -> Dict[str, any]:
        """
        Extract key elements from the plan (useful for other agents).
        
        Args:
            plan (str): The full plan text
        
        Returns:
            Dict: Parsed plan components
        """
        # Simple parsing - in production, you might use more sophisticated NLP
        lines = plan.split('\n')
        steps = []
        research_focus = []
        
        in_steps = False
        in_research = False
        
        for line in lines:
            line = line.strip()
            
            if 'PLAN:' in line:
                in_steps = True
                in_research = False
            elif 'RESEARCH FOCUS:' in line:
                in_steps = False
                in_research = True
            elif 'EXPECTED OUTCOME:' in line:
                in_steps = False
                in_research = False
            elif line.startswith('Step'):
                steps.append(line)
            elif line.startswith('-') and in_research:
                research_focus.append(line[1:].strip())
        
        return {
            "total_steps": len(steps),
            "steps": steps,
            "research_focus": research_focus
        }


# Create a global instance
planner = PlannerAgent()


if __name__ == "__main__":
    """Demo: How to use the Planner Agent"""
    print("=" * 60)
    print("Planner Agent Demo")
    print("=" * 60)
    
    # Test query
    test_query = "How does artificial intelligence learn from data?"
    
    # Create session
    session_id = memory.create_session(test_query)
    print(f"\n📋 User Query: {test_query}")
    print(f"🆔 Session ID: {session_id}")
    
    # Create plan
    print("\n" + "=" * 60)
    plan = planner.create_plan(test_query, session_id)
    print("\n📝 EXECUTION PLAN:")
    print("=" * 60)
    print(plan)
    
    # Parse plan
    print("\n" + "=" * 60)
    summary = planner.get_plan_summary(plan)
    print(f"📊 Plan Summary:")
    print(f"   Total Steps: {summary['total_steps']}")
    print(f"   Research Topics: {len(summary['research_focus'])}")
    
    # Show it's in memory
    print("\n💾 Plan stored in memory!")
    retrieved = memory.get_agent_output(session_id, "planner")
    print(f"✓ Can retrieve from memory: {retrieved[:100]}...")
    
    print("\n🎯 Planner Agent is ready to use!")
