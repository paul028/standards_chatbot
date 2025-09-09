from langchain_openai import ChatOpenAI 
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv

import asyncio
import os
import  asyncclick


@ asyncclick.command()
@ asyncclick.option('--message', default="courses admin", help="User query (default: courses admin)")
@ asyncclick.option('--model', default="gpt-4o-mini", help="OpenAI GPT model (default: gpt-4o-mini) ")
@ asyncclick.option('--zendesk_tool_url', default="http://localhost:8001/sse", help="Zendesk tool url (default: http://localhost:8001/sse)")
async def main(message, zendesk_tool_url, model):
    client =  MultiServerMCPClient({
        "zendesk": {
            "url":zendesk_tool_url,
            "transport": "sse",
        },
    })

    model = ChatOpenAI(openai_api_key=os.environ.get('OPENAI_API_KEY'), model=model)
    
    agent = create_react_agent(model, await client.get_tools())
    
    with open("mcp/prompts/system.prompt", encoding='utf-8') as file:
        system_prompt = file.read()

    messages = [ ("system", system_prompt), ("human", message) ]

    result = await agent.ainvoke({"messages": messages})
    for m in result['messages']:
            m.pretty_print()

    return result['messages']


if __name__ == "__main__":

    # setup environment variables - reads the .env file and loads as OS environment variables
    load_dotenv()
    
    asyncio.run(main())