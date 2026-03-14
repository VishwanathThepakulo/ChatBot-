# 1️⃣ LLM API Wrapper with FastAPI
# Build a REST API using FastAPI that:
# Accepts user prompt
# Calls OpenAI / Groq
# Returns structured JSON response
# Logs prompts & responses in MongoDB
# Concepts Covered:
# FastAPI, request models, async calls, environment variables.




from langchain.chat_models import init_chat_model
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
# from pymongo import MongoClient
# from pymongo.operations import SearchIndexModel
from motor.motor_asyncio import AsyncIOMotorClient
import os
import time
import asyncio



app = FastAPI()
load_dotenv()
class UserQuery(BaseModel):
    query : str

class ChatBot():
    def __init__(self):
        api_key = os.getenv('api_key')
        db_credentials = os.getenv('DB_CREDENTIALS')
        if not api_key:
            raise ValueError("API_Key not found")
        if not db_credentials:
            raise ValueError("Db credentials not found")
        self.model = init_chat_model(
            model='openai/gpt-oss-120b',
            model_provider='groq',
            api_key = api_key,
            temperature=0.7,
        )    
        # self.mongo_client = MongoClient(db_credentials)
        self.client =  AsyncIOMotorClient(db_credentials)
        self.collection = self.client['ChatBot']['Input_Output']
        
        
    async def bot(self,query):
        response = await self.model.ainvoke(query)
        ingestion_data = {
            'query': query,
            'response': response.content,
            'timestamp': time.time()
        }
        result = await self.collection.insert_one(ingestion_data)
        print(result.inserted_id)
        return response
    
    
chatbot = ChatBot()
@app.post('/query')
async def botapi(query:UserQuery):
    print('============>\n',query)
    response = await chatbot.bot(query.query)
    return {
        "Status":200,
        "User_Query":query.query,
        "Response":response.content
    }
    

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",              
        host='localhost',
        port=9000,
        # reload = True     
    )








