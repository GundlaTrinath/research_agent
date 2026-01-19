"""
Multi-Agent AI System - Streamlit Web Interface

A beautiful, interactive interface for the multi-agent AI system.

Features:
- Query submission
- Real-time workflow progress
- Agent output visualization
- Session history
- Clean, modern design

Run: streamlit run app.py
"""

import streamlit as st
import sys
import time
from datetime import datetime
from orchestrator.multi_agent_orchestrator import orchestrator
from memory.agent_memory import memory
import config

# Page configuration
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1f77b4, #2ca02c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .agent-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
    }
    .agent-working {
        background: linear-gradient(90deg, #e3f2fd, #bbdefb);
        border-left: 4px solid #2196f3;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        animation: pulse 2s infinite;
    }
    .agent-completed {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .agent-pending {
        background-color: #f5f5f5;
        border-left: 4px solid #9e9e9e;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        opacity: 0.6;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #1f77b4, #2ca02c);
        color: white;
        font-weight: bold;
        border: none;
        padding: 0.75rem;
        border-radius: 0.5rem;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .workflow-step {
        display: flex;
        align-items: center;
        padding: 0.5rem;
        margin: 0.25rem 0;
    }
    .step-icon {
        font-size: 1.5rem;
        margin-right: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'current_result' not in st.session_state:
    st.session_state.current_result = None
if 'workflow_running' not in st.session_state:
    st.session_state.workflow_running = False
if 'workflow_status' not in st.session_state:
    st.session_state.workflow_status = {}
if 'current_session_id' not in st.session_state:
    st.session_state.current_session_id = None

# Header
st.markdown(f'<div class="main-header">{config.APP_ICON} {config.APP_TITLE}</div>', unsafe_allow_html=True)
st.markdown("---")

# Mode indicator
if config.MOCK_MODE:
    st.info("🎭 **Running in MOCK MODE** - Using simulated responses for testing")

# Sidebar
with st.sidebar:
    st.header("📚 Session History")
    
    # Get recent sessions
    recent_sessions = memory.get_recent_sessions(limit=10)
    
    if recent_sessions:
        for session in recent_sessions:
            with st.expander(f"📝 {session['session_id']}", expanded=False):
                st.write(f"**Query:** {session['user_query'][:100]}...")
                st.write(f"**Status:** {session['status']}")
                st.write(f"**Iterations:** {session.get('iterations', 0)}")
                st.write(f"**Timestamp:** {session['timestamp']}")
                
                if st.button(f"Load", key=f"load_{session['session_id']}"):
                    st.session_state.current_result = {
                        'session_id': session['session_id'],
                        'user_query': session['user_query'],
                        'final_output': session.get('final_output', ''),
                        'iteration': session.get('iterations', 0),
                        'decision': 'COMPLETED',
                        'messages': []
                    }
                    st.rerun()
    else:
        st.write("No sessions yet. Submit a query to get started!")
    
    st.markdown("---")
    
    # System info
    st.markdown("### ⚙️ System Configuration")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Sessions", len(memory.get_all_sessions()))
    with col2:
        st.metric("Max Iterations", config.MAX_ITERATIONS)
    
    with st.expander("📊 Model Settings", expanded=False):
        st.caption(f"**Model:** {config.LLM_MODEL}")
        st.caption(f"**Temperature:** {config.LLM_TEMPERATURE}")
        st.caption(f"**Max Tokens:** {config.MAX_TOKENS}")
        st.caption(f"**Web Search:** {'✅ Enabled' if config.ENABLE_WEB_SEARCH else '❌ Disabled'}")
        
    # Mode indicator at bottom
    st.markdown("---")
    if config.MOCK_MODE:
        st.warning("🎭 **MOCK MODE**\nUsing simulated responses", icon="⚠️")
    else:
        st.success("🌐 **LIVE MODE**\nConnected to LLM API", icon="✅")

# Main content area
st.header("💬 Submit Your Question")

# Query input
user_query = st.text_area(
    "Ask anything - our multi-agent AI system will research and analyze it:",
    height=120,
    placeholder="Examples:\n• What is quantum computing and how does it work?\n• Explain the difference between AI and machine learning\n• How do neural networks learn from data?",
    help="The system uses 4 specialized agents to provide comprehensive answers",
    disabled=st.session_state.workflow_running
)

# Submit button
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    if st.button("🚀 Start Analysis", disabled=st.session_state.workflow_running, use_container_width=True):
        if user_query.strip():
            st.session_state.workflow_running = True
            st.rerun()
        else:
            st.warning("⚠️ Please enter a question")
with col2:
    if st.button("🗑️ Clear Results", disabled=st.session_state.workflow_running, use_container_width=True):
        st.session_state.current_result = None
        st.session_state.workflow_status = {}
        st.rerun()

# Real-time workflow execution
if st.session_state.workflow_running and user_query.strip():
    st.markdown("---")
    st.header("🔄 Multi-Agent System in Action")
    
    # Workflow status container
    status_container = st.container()
    
    # Progress tracking
    workflow_steps = [
        ("planner", "🤔 Planner Agent", "Creating strategic execution plan..."),
        ("researcher", "🔍 Research Agent", "Gathering information from web sources..."),
        ("analyst", "📊 Analyst Agent", "Synthesizing insights and analysis..."),
        ("reviewer", "✅ Reviewer Agent", "Evaluating quality and making decision..."),
        ("complete", "🎯 Finalizing", "Preparing final output...")
    ]
    
    with status_container:
        # Create placeholders for each step
        step_placeholders = {}
        for step_key, step_name, step_desc in workflow_steps:
            step_placeholders[step_key] = st.empty()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Show initial state
        for i, (step_key, step_name, step_desc) in enumerate(workflow_steps):
            with step_placeholders[step_key]:
                st.markdown(f'<div class="agent-pending"><div class="workflow-step"><span class="step-icon">⏳</span><strong>{step_name}</strong>: Pending...</div></div>', unsafe_allow_html=True)
        
        # Execute workflow with real-time updates
        try:
            # Create session
            session_id = memory.create_session(user_query)
            st.session_state.current_session_id = session_id
            
            # Step 1: Planner
            with step_placeholders["planner"]:
                st.markdown(f'<div class="agent-working"><div class="workflow-step"><span class="step-icon">🤔</span><strong>🤔 Planner Agent</strong>: Working...</div></div>', unsafe_allow_html=True)
            progress_bar.progress(0.2)
            status_text.info("🤔 Planner is creating the execution plan...")
            
            # Import and run planner
            from agents.planner import planner
            plan = planner.create_plan(user_query, session_id)
            
            with step_placeholders["planner"]:
                st.markdown(f'<div class="agent-completed"><div class="workflow-step"><span class="step-icon">✅</span><strong>🤔 Planner Agent</strong>: Complete!</div></div>', unsafe_allow_html=True)
            time.sleep(0.5)
            
            # Step 2: Researcher
            with step_placeholders["researcher"]:
                st.markdown(f'<div class="agent-working"><div class="workflow-step"><span class="step-icon">🔍</span><strong>🔍 Research Agent</strong>: Working...</div></div>', unsafe_allow_html=True)
            progress_bar.progress(0.4)
            status_text.info("🔍 Researcher is gathering information...")
            
            from agents.researcher_enhanced import researcher
            research = researcher.conduct_research(session_id)
            
            with step_placeholders["researcher"]:
                st.markdown(f'<div class="agent-completed"><div class="workflow-step"><span class="step-icon">✅</span><strong>🔍 Research Agent</strong>: Complete!</div></div>', unsafe_allow_html=True)
            time.sleep(0.5)
            
            # Step 3: Analyst
            with step_placeholders["analyst"]:
                st.markdown(f'<div class="agent-working"><div class="workflow-step"><span class="step-icon">📊</span><strong>📊 Analyst Agent</strong>: Working...</div></div>', unsafe_allow_html=True)
            progress_bar.progress(0.6)
            status_text.info("📊 Analyst is synthesizing insights...")
            
            from agents.analyst import analyst
            analysis = analyst.analyze(session_id)
            
            with step_placeholders["analyst"]:
                st.markdown(f'<div class="agent-completed"><div class="workflow-step"><span class="step-icon">✅</span><strong>📊 Analyst Agent</strong>: Complete!</div></div>', unsafe_allow_html=True)
            time.sleep(0.5)
            
            # Step 4: Reviewer
            with step_placeholders["reviewer"]:
                st.markdown(f'<div class="agent-working"><div class="workflow-step"><span class="step-icon">✅</span><strong>✅ Reviewer Agent</strong>: Working...</div></div>', unsafe_allow_html=True)
            progress_bar.progress(0.8)
            status_text.info("✅ Reviewer is evaluating quality...")
            
            from agents.reviewer import reviewer
            review = reviewer.review(session_id)
            
            with step_placeholders["reviewer"]:
                st.markdown(f'<div class="agent-completed"><div class="workflow-step"><span class="step-icon">✅</span><strong>✅ Reviewer Agent</strong>: Complete!</div></div>', unsafe_allow_html=True)
            time.sleep(0.5)
            
            # Step 5: Finalize
            with step_placeholders["complete"]:
                st.markdown(f'<div class="agent-working"><div class="workflow-step"><span class="step-icon">🎯</span><strong>🎯 Finalizing</strong>: Working...</div></div>', unsafe_allow_html=True)
            progress_bar.progress(0.9)
            status_text.info("🎯 Preparing final output...")
            
            context = memory.get_session_context(session_id)
            final_output = context['agents']['analyst']['output']
            memory.set_final_output(session_id, final_output)
            
            with step_placeholders["complete"]:
                st.markdown(f'<div class="agent-completed"><div class="workflow-step"><span class="step-icon">✅</span><strong>🎯 Finalizing</strong>: Complete!</div></div>', unsafe_allow_html=True)
            
            progress_bar.progress(1.0)
            status_text.success("🎉 Workflow Complete!")
            time.sleep(1)
            
            # Store result
            st.session_state.current_result = {
                'session_id': session_id,
                'user_query': user_query,
                'final_output': final_output,
                'iteration': context.get('iterations', 0),
                'decision': 'COMPLETED',
                'messages': []
            }
            
            st.session_state.workflow_running = False
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error during workflow execution: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
            st.session_state.workflow_running = False

# Display results if available
if st.session_state.current_result and not st.session_state.workflow_running:
    st.markdown("---")
    st.header("✨ Analysis Results")
    
    result = st.session_state.current_result
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📋 Session", result['session_id'][-8:])
    with col2:
        st.metric("🔄 Iterations", f"{result.get('iteration', 0)}/{config.MAX_ITERATIONS}")
    with col3:
        st.metric("✅ Status", result.get('decision', 'COMPLETED'))
    with col4:
        total_agents = 4
        st.metric("🤖 Agents", f"{total_agents}/{total_agents}")
    
    # Final Output - Main highlight
    st.markdown("### 🎯 Final Answer")
    st.markdown('<div class="success-box">', unsafe_allow_html=True)
    st.markdown(result.get('final_output', 'No output available'))
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Agent outputs - Detailed breakdown
    st.markdown("### 🤖 Detailed Agent Breakdown")
    
    # Get session context
    session_context = memory.get_session_context(result['session_id'])
    
    if 'agents' in session_context:
        agents_info = [
            ("planner", "🤔 Planner Agent", "Strategic Execution Plan", "#2196f3"),
            ("research", "🔍 Research Agent", "Information Gathering", "#ff9800"),
            ("analyst", "📊 Analyst Agent", "Insight Synthesis", "#4caf50"),
            ("reviewer", "✅ Reviewer Agent", "Quality Control", "#9c27b0")
        ]
        
        # Create tabs for each agent
        tabs = st.tabs([f"{name}" for _, name, _, _ in agents_info])
        
        for i, (agent_key, agent_name, agent_desc, color) in enumerate(agents_info):
            with tabs[i]:
                if agent_key in session_context['agents']:
                    agent_data = session_context['agents'][agent_key]
                    
                    # Agent header
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**{agent_desc}**")
                    with col2:
                        st.caption(f"⏰ {agent_data.get('timestamp', 'N/A')}")
                    
                    # Show metadata if available
                    if 'metadata' in agent_data:
                        metadata = agent_data['metadata']
                        if agent_key == 'reviewer':
                            col1, col2 = st.columns(2)
                            with col1:
                                if 'score' in metadata:
                                    st.metric("Quality Score", f"{metadata['score']}/10")
                            with col2:
                                if 'decision' in metadata:
                                    decision = metadata['decision']
                                    st.metric("Decision", decision)
                    
                    st.markdown("---")
                    
                    # Output
                    output = agent_data.get('output', 'No output')
                    
                    # Display in a nice container
                    st.markdown('<div class="agent-box">', unsafe_allow_html=True)
                    if len(output) > 2000:
                        st.text_area(
                            "Agent Output:",
                            output,
                            height=400,
                            key=f"output_{agent_key}_{result['session_id']}",
                            label_visibility="collapsed"
                        )
                    else:
                        st.markdown(output)
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.warning(f"No output from {agent_name}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem 0;">
    <p>Multi-Agent AI System powered by LangChain, LangGraph, and Streamlit</p>
    <p>Built with ❤️ for learning and exploration</p>
</div>
""", unsafe_allow_html=True)
