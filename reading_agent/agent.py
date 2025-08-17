from google.adk.agents import Agent 
from google.adk.runners import Runner 
from google.adk.sessions import InMemorySessionService 
from google.genai import types
import uuid 
import asyncio
from pydantic import BaseModel, Field 
from dotenv import load_dotenv 

load_dotenv()


APP_NAME    = "Reading_App" 
USER_ID     = "Bob"
SESSION_ID  = str(uuid.uuid4())

initial_state = {
    "current_book": "Rich Dad, Poor Dad",
    "chapter": "chapter one"
}

class ReadingInfo(BaseModel):
    current_book: str = Field(description="Book that is currently read")
    chapter: str = Field(description="Chapter that is currently read")

async def main(): 
    reading_agent = Agent(
        name="reading_agent",
        model="gemini-2.0-flash",
        description="A reading partner agent for sharing books read.",
        instruction="""
            Your are a reading partner. Use the information about the user to answer quetions.
        """,
        # output_schema=ReadingInfo,
        # output_key="state"
    )

    session_service = InMemorySessionService()
    runner = Runner(
        agent=reading_agent,
        app_name=APP_NAME,
        session_service=session_service
    )

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state=initial_state
    )

    msg = types.Content(role="user", parts=[types.Part(text=f"I'm almost done with the book. You know the book I'm talking about?")])

    for event in runner.run(user_id=USER_ID, session_id=SESSION_ID, new_message=msg):
        if event.is_final_response() and event.content: 
            response_text = event.content.parts[0].text 
            print(f'[agent]: {response_text}')

    # print("Type 'exit' to end the chat")
    # while True:
    #     user_prompt = input(f'[{USER_ID}]:')
    #     msg = types.Content(role="user", parts=[types.Part(text=user_prompt)])
    #     async for event in runner.run(user_id=USER_ID, session_id=SESSION_ID, new_message=msg):
    #         if event.is_final_response() and event.content: 
    #             response_text = event.content.parts[0].text 
    #             print(f'[agent]: {response_text}')
    #     if user_prompt == 'exit':
    #         break

if __name__ == '__main__':
    asyncio.run(main())