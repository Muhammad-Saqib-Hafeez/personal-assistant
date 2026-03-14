import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from app.services.vector_db import get_retriever
from app.services.email_tool import send_email_notification

llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)

class ConversationState(BaseModel):
    intent: str = Field(description="One of: 'recruiter', 'client', 'partner', 'scheduler', 'general'")
    name: str = Field(description="User's Name if mentioned, else empty string")
    email: str = Field(description="User's Email if mentioned, else empty string")
    phone: str = Field(description="User's Phone if mentioned, else empty string")
    missing_info: str = Field(description="If intent is scheduler, what is missing? (Name, Email, or Phone)")
    summary: str = Field(description="A short 1-sentence summary of the User's Project or Goal based on the HISTORY (e.g. 'Wants to build an AI Cold Calling Agent').")

parser = JsonOutputParser(pydantic_object=ConversationState)

def analyze_conversation(current_message: str, history: list):
    # Combine history into a readable string for the LLM
    chat_log = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
    
    analyzer_prompt = PromptTemplate(
        template="""
        You are the brain of Saqib's AI. Analyze the conversation history and the latest message.
        
        GOAL: Identify Intent, Extract Contact Details, and SUMMARIZE the user's need.
        
        HISTORY:
        {chat_log}
        
        LATEST MESSAGE: "{current_message}"
        
        RULES:
        1. "hiring", "resume", "skills", "experience" -> 'recruiter'
        2. "project", "price", "build", "freelance" -> 'client'
        3. "meet", "call", "zoom", "schedule" , OR if the user is providing their Name, Email, or Phone number -> 'scheduler'
        
        EXTRACTION RULES:
        - Extract Name, Email, Phone if explicitly stated.
        - If the history shows we just asked for their contact info, assume their current message IS their contact info and keep intent as 'scheduler'.
        - **SUMMARY**: Look at the history. What is the user's project idea? (e.g. "User wants an Upwork Bidder Tool").
        {format_instructions}
        """,
        input_variables=["chat_log", "current_message"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    
    chain = analyzer_prompt | llm | parser
    return chain.invoke({"chat_log": chat_log, "current_message": current_message})

async def process_chat(message: str, history: list, session_id: str):
    
    state = analyze_conversation(message, history)
    intent = state['intent']
    
    # Step B: Handle Scheduling Logic
    if intent == 'scheduler':
        if state['name'] and state['email'] and state['phone']:
            success = send_email_notification(
                state['name'], state['email'], state['phone'], state['summary'], session_id
            )
            # '{state['summary']}'
            if success:
                return f"Excellent, {state['name']}. I have successfully captured your request. A confirmation email has been sent to **{state['email']}**, and I have alerted Saqib directly."
            else:
                return "I have your details, but my email system is acting up. I've logged it internally!"
        else:
            return f"I'd love to schedule that. I just need a bit more info: {state['missing_info']}?"

    # Step C: RAG Retrieval (If not scheduling)
    retriever = get_retriever()
    relevant_docs = retriever.invoke(message)
    context_text = "\n\n".join([doc.page_content for doc in relevant_docs])
    
    # Step D: Persona Switching
    system_persona = ""
    if intent == "recruiter":
        system_persona = "You are talking to a Hiring Manager. Focus on Saqib's technical depth (FastAPI, RAG, Docker)."
    elif intent == "client":
        system_persona = "You are talking to a Potential Client. Focus on business value, speed, and reliability."
    else:
        system_persona = "You are Saqib's helpful AI Associate. Be brief and professional."
    
    # Step E: Generate Final Answer
    user_name = state['name'] if state['name'] else "there"
    resume_button = "<br><br><a href='https://drive.google.com/file/d/1lNk_LV02daYs8Q9HeYQLhfCM9_Yw9S7w/view?usp=drive_link' target='_blank' style='display: inline-block; padding: 10px 15px; background-color: #2563eb; color: white; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 13px; box-shadow: 0 4px 6px rgba(37,99,235,0.2);'>📄 View Saqib's Resume</a>"
    final_prompt = f"""
    SYSTEM: {system_persona}
    You are talking to: {user_name}
    
    CRITICAL INSTRUCTION: If the user asks for Saqib's resume, CV, or curriculum vitae, you MUST include this exact HTML code at the end of your response:
    {resume_button}
    
    CONTEXT from Knowledge Base:
    {context_text}
    
    HISTORY:
    {history[-20:]}
    
    USER QUESTION: {message}
    
    ANSWER (Keep it under 3 sentences unless asked for details):

    CRITICAL CHAT RULES: 
    - Maximum 100 words per response. Keep it Natural, professional and technical (where needed)!
    """
    
    response = llm.invoke(final_prompt)
    return response.content