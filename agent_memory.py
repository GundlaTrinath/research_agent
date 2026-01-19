"""
Memory Management System for Multi-Agent AI

This module provides a simple but effective memory system that:
1. Stores agent outputs and conversation history
2. Persists data to JSON files
3. Enables agents to access previous context
4. Tracks the complete workflow for each query

Think of this as the "brain" that remembers everything.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import config

class AgentMemory:
    """
    Manages storage and retrieval of agent interactions.
    
    Structure of a session:
    {
        "session_id": "unique_id",
        "user_query": "original question",
        "timestamp": "2026-01-19 10:30:00",
        "agents": {
            "planner": {"output": "...", "timestamp": "..."},
            "research": {"output": "...", "timestamp": "..."},
            "analyst": {"output": "...", "timestamp": "..."},
            "reviewer": {"output": "...", "decision": "...", "timestamp": "..."}
        },
        "iterations": 1,
        "final_output": "...",
        "status": "completed"
    }
    """
    
    def __init__(self):
        """Initialize memory system and ensure storage directory exists."""
        self.memory_dir = config.MEMORY_DIR
        self.memory_file = os.path.join(self.memory_dir, config.MEMORY_FILE)
        
        # Create directory if it doesn't exist
        os.makedirs(self.memory_dir, exist_ok=True)
        
        # Load existing memory or create new
        self.sessions = self._load_memory()
    
    def _load_memory(self) -> Dict:
        """
        Load memory from JSON file.
        
        Returns:
            Dict: All stored sessions
        """
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️ Error loading memory: {e}")
                return {}
        return {}
    
    def _save_memory(self):
        """Save current memory state to JSON file."""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.sessions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error saving memory: {e}")
    
    def create_session(self, user_query: str, session_id: Optional[str] = None) -> str:
        """
        Create a new session for a user query.
        
        Args:
            user_query (str): The user's question/request
            session_id (str): Optional custom session ID
        
        Returns:
            str: The session ID
        """
        if session_id is None:
            # Generate session ID from timestamp
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.sessions[session_id] = {
            "session_id": session_id,
            "user_query": user_query,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "agents": {},
            "iterations": 0,
            "final_output": None,
            "status": "in_progress"
        }
        
        self._save_memory()
        return session_id
    
    def store_agent_output(
        self, 
        session_id: str, 
        agent_name: str, 
        output: str, 
        metadata: Optional[Dict] = None
    ):
        """
        Store output from an agent.
        
        Args:
            session_id (str): Session identifier
            agent_name (str): Name of agent (planner, research, analyst, reviewer)
            output (str): The agent's output
            metadata (Dict): Additional data (e.g., decision, confidence)
        """
        if session_id not in self.sessions:
            print(f"⚠️ Session {session_id} not found!")
            return
        
        agent_data = {
            "output": output,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Add any additional metadata
        if metadata:
            agent_data.update(metadata)
        
        self.sessions[session_id]["agents"][agent_name] = agent_data
        self._save_memory()
    
    def get_agent_output(self, session_id: str, agent_name: str) -> Optional[str]:
        """
        Retrieve output from a specific agent.
        
        Args:
            session_id (str): Session identifier
            agent_name (str): Name of agent
        
        Returns:
            Optional[str]: Agent's output or None if not found
        """
        if session_id in self.sessions:
            agents = self.sessions[session_id].get("agents", {})
            if agent_name in agents:
                return agents[agent_name].get("output")
        return None
    
    def get_session_context(self, session_id: str) -> Dict:
        """
        Get all context for a session (useful for agents to see what others did).
        
        Args:
            session_id (str): Session identifier
        
        Returns:
            Dict: Complete session data
        """
        return self.sessions.get(session_id, {})
    
    def increment_iteration(self, session_id: str):
        """
        Increment the iteration counter (for research-review loops).
        
        Args:
            session_id (str): Session identifier
        """
        if session_id in self.sessions:
            self.sessions[session_id]["iterations"] += 1
            self._save_memory()
    
    def set_final_output(self, session_id: str, final_output: str):
        """
        Store the final output and mark session as complete.
        
        Args:
            session_id (str): Session identifier
            final_output (str): The final answer to user's query
        """
        if session_id in self.sessions:
            self.sessions[session_id]["final_output"] = final_output
            self.sessions[session_id]["status"] = "completed"
            self.sessions[session_id]["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._save_memory()
    
    def get_all_sessions(self) -> List[Dict]:
        """
        Get all sessions (useful for displaying history).
        
        Returns:
            List[Dict]: List of all sessions
        """
        return list(self.sessions.values())
    
    def get_recent_sessions(self, limit: int = 5) -> List[Dict]:
        """
        Get most recent sessions.
        
        Args:
            limit (int): Number of sessions to return
        
        Returns:
            List[Dict]: Recent sessions, newest first
        """
        sessions = sorted(
            self.sessions.values(),
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )
        return sessions[:limit]
    
    def clear_session(self, session_id: str):
        """
        Delete a specific session.
        
        Args:
            session_id (str): Session identifier
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            self._save_memory()
    
    def clear_all(self):
        """Clear all memory (use with caution!)."""
        self.sessions = {}
        self._save_memory()
    
    def export_session(self, session_id: str, filepath: str):
        """
        Export a session to a separate JSON file.
        
        Args:
            session_id (str): Session identifier
            filepath (str): Where to save the export
        """
        if session_id in self.sessions:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.sessions[session_id], f, indent=2, ensure_ascii=False)
            print(f"✅ Session exported to {filepath}")
        else:
            print(f"❌ Session {session_id} not found")


# Global instance for easy access
memory = AgentMemory()


if __name__ == "__main__":
    """Demo: How to use the memory system"""
    print("=" * 60)
    print("Memory System Demo")
    print("=" * 60)
    
    # Create a test session
    session_id = memory.create_session("What is machine learning?")
    print(f"\n✅ Created session: {session_id}")
    
    # Simulate agent outputs
    memory.store_agent_output(
        session_id, 
        "planner", 
        "Plan: 1. Define ML 2. Give examples 3. Explain applications"
    )
    print("✅ Stored planner output")
    
    memory.store_agent_output(
        session_id,
        "research",
        "ML is a subset of AI where systems learn from data..."
    )
    print("✅ Stored research output")
    
    memory.store_agent_output(
        session_id,
        "analyst",
        "Key insight: ML enables computers to improve without explicit programming"
    )
    print("✅ Stored analyst output")
    
    memory.store_agent_output(
        session_id,
        "reviewer",
        "Quality: Good. Comprehensive answer provided.",
        metadata={"decision": "approve", "confidence": 0.9}
    )
    print("✅ Stored reviewer output")
    
    # Set final output
    memory.set_final_output(
        session_id,
        "Machine learning is a type of AI that learns from data to make predictions."
    )
    print("✅ Set final output")
    
    # Retrieve session
    print(f"\n📋 Session Context:")
    context = memory.get_session_context(session_id)
    print(json.dumps(context, indent=2))
    
    print(f"\n💾 Memory saved to: {memory.memory_file}")
    print("\n🎯 The memory system is ready!")
