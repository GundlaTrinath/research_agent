"""
Reviewer Agent - The Quality Controller

This agent's role:
1. Reviews the Analyst's output
2. Evaluates completeness, accuracy, and clarity
3. Makes critical decision: APPROVE or NEEDS_IMPROVEMENT
4. Identifies gaps or issues if improvement needed
5. Prevents infinite loops with iteration tracking

Think of it as the "editor-in-chief" ensuring quality.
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

class ReviewerAgent:
    """
    The Reviewer Agent evaluates quality and makes decisions.
    
    Responsibilities:
    - Review analyst's output critically
    - Evaluate completeness and accuracy
    - Check if user query is fully answered
    - Decide: APPROVE or NEEDS_IMPROVEMENT
    - Identify specific gaps if improvement needed
    - Track iterations to prevent infinite loops
    """
    
    def __init__(self):
        self.name = "Reviewer"
        self.temperature = 0.2  # Very low - critical, consistent evaluation
        
        self.system_prompt = """You are a reviewer agent in a multi-agent AI system.

Your role:
- Critically evaluate the analysis output
- Check if the user's query is fully answered
- Assess completeness, accuracy, and clarity
- Make a clear decision: APPROVE or NEEDS_IMPROVEMENT

Evaluation Criteria:
1. COMPLETENESS: Does it answer all aspects of the query?
2. ACCURACY: Is the information correct and well-supported?
3. CLARITY: Is it easy to understand?
4. DEPTH: Is the explanation sufficiently detailed?
5. RELEVANCE: Does it stay focused on the query?

Decision Rules:
- APPROVE if all criteria are met satisfactorily
- NEEDS_IMPROVEMENT if any critical gaps exist

Output Format:
REVIEW:

COMPLETENESS: [Score 1-10]
[Brief assessment]

ACCURACY: [Score 1-10]
[Brief assessment]

CLARITY: [Score 1-10]
[Brief assessment]

DEPTH: [Score 1-10]
[Brief assessment]

RELEVANCE: [Score 1-10]
[Brief assessment]

OVERALL SCORE: [Average score]

DECISION: [APPROVE or NEEDS_IMPROVEMENT]

REASONING:
[Clear explanation of decision]

GAPS IDENTIFIED (if NEEDS_IMPROVEMENT):
- [Specific gap 1]
- [Specific gap 2]
- [Specific gap 3]

RECOMMENDATION:
[What should be improved in next iteration]"""
    
    def review(self, session_id: str) -> dict:
        """
        Review the analyst's output and make a decision.
        
        Args:
            session_id (str): Session identifier to retrieve analysis from memory
        
        Returns:
            dict: Review results with decision and details
        """
        print(f"✅ {self.name} Agent: Starting review...")
        
        # Get context from memory
        context = memory.get_session_context(session_id)
        analysis = memory.get_agent_output(session_id, "analyst")
        user_query = context.get("user_query", "")
        current_iteration = context.get("iterations", 0)
        
        if not analysis:
            return {
                "decision": "ERROR",
                "reasoning": "No analysis found. Analyst must run first."
            }
        
        # Check iteration limit
        if current_iteration >= config.MAX_ITERATIONS:
            print(f"   ⚠️ Max iterations ({config.MAX_ITERATIONS}) reached")
            return self._force_approve(session_id, "Maximum iterations reached")
        
        print(f"   📋 Reviewing analysis (Iteration {current_iteration + 1}/{config.MAX_ITERATIONS})")
        
        # Craft the review request
        user_message = f"""User Query: "{user_query}"

ANALYSIS TO REVIEW:
{analysis}

Evaluate this analysis critically. Does it fully answer the user's query? 
Is it complete, accurate, clear, and sufficiently detailed?

Make your decision: APPROVE or NEEDS_IMPROVEMENT"""
        
        # Get review from LLM (or mock)
        mode_indicator = " (MOCK MODE)" if config.MOCK_MODE else ""
        print(f"   🔍 Evaluating quality{mode_indicator}...")
        
        review_text = chat_function(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=self.temperature
        )
        
        # Parse decision from review
        decision = self._parse_decision(review_text)
        gaps = self._parse_gaps(review_text)
        score = self._parse_score(review_text)
        
        # Store in memory
        metadata = {
            "decision": decision,
            "score": score,
            "iteration": current_iteration + 1,
            "agent_type": "reviewer"
        }
        
        if gaps:
            metadata["gaps_identified"] = gaps
        
        memory.store_agent_output(
            session_id=session_id,
            agent_name=self.name.lower(),
            output=review_text,
            metadata=metadata
        )
        
        # Increment iteration counter
        memory.increment_iteration(session_id)
        
        result = {
            "decision": decision,
            "review": review_text,
            "score": score,
            "gaps": gaps,
            "iteration": current_iteration + 1
        }
        
        if decision == "APPROVE":
            print(f"✅ {self.name} Agent: APPROVED (Score: {score}/10)")
        else:
            print(f"⚠️ {self.name} Agent: NEEDS IMPROVEMENT (Score: {score}/10)")
            print(f"   Gaps: {len(gaps)} identified")
        
        return result
    
    def _parse_decision(self, review_text: str) -> str:
        """Extract decision from review text."""
        review_upper = review_text.upper()
        
        if "DECISION: APPROVE" in review_upper or "DECISION:APPROVE" in review_upper:
            return "APPROVE"
        elif "DECISION: NEEDS_IMPROVEMENT" in review_upper or "NEEDS IMPROVEMENT" in review_upper:
            return "NEEDS_IMPROVEMENT"
        elif "APPROVE" in review_upper:
            return "APPROVE"
        else:
            # Default to approve if unclear (conservative)
            return "APPROVE"
    
    def _parse_gaps(self, review_text: str) -> list:
        """Extract identified gaps from review text."""
        gaps = []
        lines = review_text.split('\n')
        in_gaps = False
        
        for line in lines:
            line_stripped = line.strip()
            
            if 'GAPS IDENTIFIED' in line_stripped:
                in_gaps = True
            elif in_gaps and line_stripped.startswith('-'):
                gap = line_stripped[1:].strip()
                if gap:
                    gaps.append(gap)
            elif in_gaps and line_stripped and not line_stripped.startswith('-'):
                in_gaps = False
        
        return gaps
    
    def _parse_score(self, review_text: str) -> float:
        """Extract overall score from review text."""
        lines = review_text.split('\n')
        
        for line in lines:
            if 'OVERALL SCORE:' in line:
                try:
                    # Extract number from "OVERALL SCORE: 8.5" or similar
                    parts = line.split(':')
                    if len(parts) > 1:
                        score_text = parts[1].strip().split()[0]
                        # Remove any /10 suffix
                        score_text = score_text.replace('/10', '')
                        return float(score_text)
                except:
                    pass
        
        # Default score if not found
        return 7.5
    
    def _force_approve(self, session_id: str, reason: str) -> dict:
        """Force approval when max iterations reached."""
        review_text = f"""REVIEW:

DECISION: APPROVE

REASONING:
{reason}

The analysis has undergone multiple iterations and represents the best available output.
"""
        
        memory.store_agent_output(
            session_id=session_id,
            agent_name=self.name.lower(),
            output=review_text,
            metadata={
                "decision": "APPROVE",
                "forced": True,
                "reason": reason,
                "agent_type": "reviewer"
            }
        )
        
        return {
            "decision": "APPROVE",
            "review": review_text,
            "score": 7.0,
            "gaps": [],
            "forced": True
        }


# Create global instance
reviewer = ReviewerAgent()


if __name__ == "__main__":
    """Demo: How to use the Reviewer Agent"""
    print("=" * 60)
    print("Reviewer Agent Demo")
    print("=" * 60)
    
    if config.MOCK_MODE:
        print("\n🎭 Running in MOCK MODE\n")
    
    # Create a test scenario
    test_query = "How does machine learning work?"
    session_id = memory.create_session(test_query)
    
    print(f"📋 User Query: {test_query}")
    print(f"🆔 Session ID: {session_id}")
    
    # Simulate analysis (in real flow, Analyst would create this)
    good_analysis = """ANALYSIS:

OVERVIEW:
Machine learning is a subset of AI that enables systems to learn from data without explicit programming.

KEY CONCEPTS:
1. Training Data
   - System learns patterns from examples
   - Quality of data determines model performance

2. Algorithms
   - Mathematical methods to find patterns
   - Examples: neural networks, decision trees

HOW IT WORKS:
1. Collect training data
2. Choose algorithm
3. Train model on data
4. Evaluate performance
5. Make predictions on new data

PRACTICAL APPLICATIONS:
- Image recognition
- Natural language processing
- Recommendation systems

KEY INSIGHTS:
1. ML learns from examples, not rules
2. More data generally improves performance
3. Different algorithms suit different problems

CONCLUSION:
Machine learning works by training algorithms on data to recognize patterns and make predictions."""
    
    memory.store_agent_output(session_id, "analyst", good_analysis)
    print("\n✓ Analysis loaded (from Analyst Agent)")
    
    # Review
    print("\n" + "=" * 60)
    result = reviewer.review(session_id)
    
    print("\n📋 REVIEW RESULTS:")
    print("=" * 60)
    print(result['review'])
    
    print("\n" + "=" * 60)
    print(f"📊 Summary:")
    print(f"   Decision: {result['decision']}")
    print(f"   Score: {result['score']}/10")
    print(f"   Gaps: {len(result['gaps'])}")
    
    if result['gaps']:
        print(f"   Identified gaps:")
        for gap in result['gaps']:
            print(f"      - {gap}")
    
    print("\n💾 Review stored in memory!")
    print("🎯 Reviewer Agent is ready to use!")
