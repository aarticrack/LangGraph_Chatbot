from fastapi import FastAPI
from pydantic import BaseModel
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

app = FastAPI()

class ChatRequest(BaseModel):
    messages: str

class ChatResponse(BaseModel):
    response: str

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    config = {"configurable": {"thread_id": "1"}}

    response = chatbot.invoke(
        {'messages': [HumanMessage(content=req.messages)]},
        config=config
    )

    last_message = response["messages"][-1]
    if isinstance(last_message.content, list):
        content = last_message.content[0]['text']
    else:
        content = last_message.content

    return ChatResponse(response=content)