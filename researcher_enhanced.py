"""
Enhanced Research Agent - WITH WEB SEARCH

This agent's role:
1. Reads the plan from Planner Agent
2. Searches the web for real-time information (optional)
3. Gathers relevant information based on search results
4. Compiles comprehensive research
5. Stores findings in memory for Analyst

Now it's a REAL research agent!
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

# Import web search if enabled
if config.ENABLE_WEB_SEARCH:
    from web_search import web_searcher

class ResearchAgent:
    """
    The Research Agent gathers information based on the plan.
    NOW WITH WEB SEARCH CAPABILITY!
    
    Responsibilities:
    - Read the Planner's execution plan
    - Search the web for current information (if enabled)
    - Gather relevant information for each step
    - Compile comprehensive research findings
    - Provide factual, well-organized information
    """
    
    def __init__(self):
        self.name = "Research"
        self.temperature = 0.4  # Balanced - factual but thorough
        self.use_web_search = config.ENABLE_WEB_SEARCH
        
        self.system_prompt = """You are a research agent in a multi-agent AI system.

Your role:
- Analyze the provided web search results and information
- Extract relevant facts and insights
- Organize information clearly and logically
- Cover all aspects mentioned in the plan
- Synthesize multiple sources

Guidelines:
1. Be thorough and factual
2. Cite information from search results when available
3. Organize information by topic
4. Include definitions, mechanisms, and examples
5. Provide context and background
6. Note sources when relevant

Output Format:
RESEARCH FINDINGS:

[Topic 1]
- Key points from sources
- Definitions
- Mechanisms/How it works
- Examples

[Topic 2]
- Key points
- Additional context
- Relevant details

SOURCES CONSULTED:
- [List of key sources]

KEY INSIGHTS:
- [Most important finding 1]
- [Most important finding 2]
- [Most important finding 3]"""
    
    def conduct_research(self, session_id: str) -> str:
        """
        Conduct research based on the planner's execution plan.
        NOW INCLUDES WEB SEARCH!
        
        Args:
            session_id (str): Session identifier to retrieve plan from memory
        
        Returns:
            str: Research findings
        """
        print(f"🔍 {self.name} Agent: Starting research...")
        
        # Get the plan from memory
        context = memory.get_session_context(session_id)
        plan = memory.get_agent_output(session_id, "planner")
        user_query = context.get("user_query", "")
        
        if not plan:
            return "Error: No plan found. Planner must run first."
        
        print(f"   📋 Following plan from Planner Agent")
        
        # Step 1: Perform web search if enabled
        web_results_text = ""
        sources = []
        
        if self.use_web_search:
            print(f"   🌐 Web search enabled")
            
            # Generate search queries from plan
            search_queries = web_searcher.create_search_queries(plan, user_query)
            print(f"   📝 Generated {len(search_queries)} search queries")
            
            # Perform searches
            all_results = web_searcher.search_multiple(search_queries)
            
            # Format results for LLM
            for query, results in all_results.items():
                if results:
                    web_results_text += f"\n\n=== Search Results for: {query} ===\n"
                    web_results_text += web_searcher.format_results(results)
                    sources.extend([r['link'] for r in results[:2]])
            
            print(f"   ✓ Gathered web information from {len(sources)} sources")
        
        # Step 2: Craft the research request
        if web_results_text:
            user_message = f"""User Query: "{user_query}"

Execution Plan:
{plan}

WEB SEARCH RESULTS:
{web_results_text}

Based on the plan and web search results above, conduct comprehensive research. Synthesize the information from multiple sources and organize it clearly."""
        else:
            user_message = f"""User Query: "{user_query}"

Execution Plan:
{plan}

Based on this plan, conduct comprehensive research to gather all necessary information to answer the user's query. Be thorough and factual."""
        
        # Step 3: Get research from LLM (or mock)
        mode_indicator = " (MOCK MODE)" if config.MOCK_MODE else ""
        print(f"   🔎 Synthesizing research{mode_indicator}...")
        
        research = chat_function(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=self.temperature
        )
        
        # Step 4: Store in memory
        metadata = {
            "based_on_plan": True,
            "agent_type": "researcher",
            "web_search_used": self.use_web_search,
            "sources_count": len(sources)
        }
        
        if sources:
            metadata["sources"] = sources
        
        memory.store_agent_output(
            session_id=session_id,
            agent_name=self.name.lower(),
            output=research,
            metadata=metadata
        )
        
        print(f"✅ {self.name} Agent: Research complete!")
        return research
    
    def extract_key_findings(self, research: str) -> list:
        """
        Extract key findings from research (useful for other agents).
        
        Args:
            research (str): The full research text
        
        Returns:
            list: Key findings
        """
        findings = []
        lines = research.split('\n')
        
        in_insights = False
        for line in lines:
            line = line.strip()
            
            if 'KEY INSIGHTS:' in line:
                in_insights = True
            elif in_insights and line.startswith('-'):
                findings.append(line[1:].strip())
            elif in_insights and line and not line.startswith('-'):
                in_insights = False
        
        return findings


# Create global instance
researcher = ResearchAgent()


if __name__ == "__main__":
    """Demo: How to use the Enhanced Research Agent with Web Search"""
    print("=" * 60)
    print("Enhanced Research Agent Demo (WITH WEB SEARCH)")
    print("=" * 60)
    
    if config.MOCK_MODE:
        print("\n🎭 Running in MOCK MODE\n")
    
    if config.ENABLE_WEB_SEARCH:
        print("🌐 Web search: ENABLED")
    else:
        print("📚 Using LLM knowledge only")
    
    # Test query - something current that benefits from web search
    test_query = "What are the latest developments in AI in 2026?"
    session_id = memory.create_session(test_query)
    
    print(f"\n📋 User Query: {test_query}")
    print(f"🆔 Session ID: {session_id}")
    
    # Simulate a plan (in real flow, Planner would create this)
    mock_plan = """PLAN:
Step 1: Identify recent AI breakthroughs and announcements
Step 2: Research new AI models and technologies
Step 3: Explore practical applications
Step 4: Summarize current trends

RESEARCH FOCUS:
- Latest AI models and releases
- New AI applications and tools
- Industry developments

EXPECTED OUTCOME:
Current overview of AI developments in 2026"""
    
    memory.store_agent_output(session_id, "planner", mock_plan)
    print("\n✓ Plan loaded (from Planner Agent)")
    
    # Conduct research with web search
    print("\n" + "=" * 60)
    research = researcher.conduct_research(session_id)
    print("\n🔬 RESEARCH FINDINGS:")
    print("=" * 60)
    print(research)
    
    # Show metadata
    print("\n" + "=" * 60)
    context = memory.get_session_context(session_id)
    research_meta = context['agents']['research']
    print(f"📊 Research Metadata:")
    print(f"   • Web search used: {research_meta.get('web_search_used', False)}")
    print(f"   • Sources consulted: {research_meta.get('sources_count', 0)}")
    
    print("\n🎯 Enhanced Research Agent is ready!")
    print("💡 It can now search the web for real-time information!")
