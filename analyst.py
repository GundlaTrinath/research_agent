"""
Analyst Agent - The Synthesizer

This agent's role:
1. Reads research findings from Research Agent
2. Analyzes and synthesizes information
3. Identifies key insights and patterns
4. Creates coherent, well-structured analysis
5. Prepares comprehensive answer

Think of it as the "consultant" that makes sense of all the data.
"""

import sys
sys.path.append('..')

from memory.agent_memory import memory
import config

# Import based on mode
if config.MOCK_MODE:
    from llm_utils_enhanced import chat_with_mock as chat_function
else:
    from llm_utils_enhanced import chat_with_llm as chat_function

class AnalystAgent:
    """
    The Analyst Agent synthesizes research into insights.
    
    Responsibilities:
    - Read research findings from memory
    - Analyze information comprehensively
    - Identify key insights and patterns
    - Synthesize into clear, structured analysis
    - Connect concepts and provide context
    """
    
    def __init__(self):
        self.name = "Analyst"
        self.temperature = 0.5  # Balanced - analytical yet insightful
        
        self.system_prompt = """You are an analyst agent in a multi-agent AI system.

Your role:
- Analyze research findings comprehensively
- Synthesize information from multiple sources
- Identify key insights and patterns
- Create clear, well-structured explanations
- Connect concepts and provide context
- Make complex information accessible

Guidelines:
1. Start with a clear summary
2. Break down complex concepts
3. Highlight key insights
4. Use examples to illustrate points
5. Connect related ideas
6. Maintain logical flow
7. Be thorough but concise

Output Format:
ANALYSIS:

OVERVIEW:
[2-3 sentence summary of the topic]

KEY CONCEPTS:
1. [Concept 1]
   - Explanation
   - Significance

2. [Concept 2]
   - Explanation
   - Significance

HOW IT WORKS:
[Step-by-step explanation of mechanisms/processes]

PRACTICAL APPLICATIONS:
- [Application 1 with context]
- [Application 2 with context]
- [Application 3 with context]

KEY INSIGHTS:
1. [Most important takeaway 1]
2. [Most important takeaway 2]
3. [Most important takeaway 3]

CONCLUSION:
[Clear, concise summary that directly answers the user's query]"""
    
    def analyze(self, session_id: str) -> str:
        """
        Analyze research findings and create synthesis.
        
        Args:
            session_id (str): Session identifier to retrieve research from memory
        
        Returns:
            str: Analytical synthesis
        """
        print(f"📊 {self.name} Agent: Starting analysis...")
        
        # Get context from memory
        context = memory.get_session_context(session_id)
        plan = memory.get_agent_output(session_id, "planner")
        research = memory.get_agent_output(session_id, "research")
        user_query = context.get("user_query", "")
        
        if not research:
            return "Error: No research found. Research Agent must run first."
        
        print(f"   📋 Analyzing research findings")
        
        # Craft the analysis request
        user_message = f"""User Query: "{user_query}"

RESEARCH FINDINGS:
{research}

Based on the research above, provide a comprehensive analysis that:
1. Synthesizes the information clearly
2. Explains key concepts and how they work
3. Identifies practical applications
4. Highlights the most important insights
5. Provides a clear answer to the user's query

Make the analysis thorough yet accessible."""
        
        # Get analysis from LLM (or mock)
        mode_indicator = " (MOCK MODE)" if config.MOCK_MODE else ""
        print(f"   💭 Synthesizing insights{mode_indicator}...")
        
        analysis = chat_function(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=self.temperature
        )
        
        # Store in memory
        memory.store_agent_output(
            session_id=session_id,
            agent_name=self.name.lower(),
            output=analysis,
            metadata={
                "based_on_research": True,
                "agent_type": "analyst"
            }
        )
        
        print(f"✅ {self.name} Agent: Analysis complete!")
        return analysis
    
    def extract_conclusion(self, analysis: str) -> str:
        """
        Extract the conclusion from analysis (useful for final output).
        
        Args:
            analysis (str): The full analysis text
        
        Returns:
            str: Conclusion text
        """
        lines = analysis.split('\n')
        conclusion_lines = []
        in_conclusion = False
        
        for line in lines:
            line_stripped = line.strip()
            
            if 'CONCLUSION:' in line_stripped:
                in_conclusion = True
            elif in_conclusion:
                if line_stripped and not line_stripped.startswith(('KEY', 'OVERVIEW', 'HOW', 'PRACTICAL')):
                    conclusion_lines.append(line_stripped)
        
        return ' '.join(conclusion_lines) if conclusion_lines else analysis[:200]


# Create global instance
analyst = AnalystAgent()


if __name__ == "__main__":
    """Demo: How to use the Analyst Agent"""
    print("=" * 60)
    print("Analyst Agent Demo")
    print("=" * 60)
    
    if config.MOCK_MODE:
        print("\n🎭 Running in MOCK MODE\n")
    
    # Create a test scenario
    test_query = "How does blockchain technology work?"
    session_id = memory.create_session(test_query)
    
    print(f"📋 User Query: {test_query}")
    print(f"🆔 Session ID: {session_id}")
    
    # Simulate research (in real flow, Researcher would create this)
    mock_research = """RESEARCH FINDINGS:

BLOCKCHAIN TECHNOLOGY
- Distributed ledger technology
- Uses cryptographic hashing
- Decentralized network of nodes
- Immutable record-keeping
- Consensus mechanisms (Proof of Work, Proof of Stake)

KEY COMPONENTS:
- Blocks: Contain transaction data
- Chain: Blocks linked cryptographically
- Nodes: Network participants
- Mining: Process of adding new blocks

APPLICATIONS:
- Cryptocurrency (Bitcoin, Ethereum)
- Supply chain tracking
- Smart contracts
- Digital identity verification

SOURCES CONSULTED:
- Wikipedia, IBM, GeeksforGeeks

KEY INSIGHTS:
- Blockchain ensures data integrity through cryptography
- Decentralization removes need for central authority
- Transparency and security are key benefits"""
    
    memory.store_agent_output(session_id, "research", mock_research)
    print("\n✓ Research loaded (from Research Agent)")
    
    # Analyze
    print("\n" + "=" * 60)
    analysis = analyst.analyze(session_id)
    print("\n📊 ANALYSIS:")
    print("=" * 60)
    print(analysis)
    
    # Extract conclusion
    print("\n" + "=" * 60)
    conclusion = analyst.extract_conclusion(analysis)
    print(f"📝 Conclusion:\n{conclusion}")
    
    print("\n💾 Analysis stored in memory!")
    print("🎯 Analyst Agent is ready to use!")
