import os
import chainlit as cl
from dotenv import load_dotenv
from chat_logic import ChatLogic

load_dotenv()

OPENAI_KEY = os.getenv('OPENAI_KEY')
RESEND_KEY = os.getenv('RESEND_KEY')
ASSISTANT_ID = os.getenv('ASSISTANT_ID')


@cl.on_chat_start
async def on_chat_start():
    cl.user_session.set("chat_logic", ChatLogic(
        openai_key=OPENAI_KEY,
        resend_key=RESEND_KEY,
        assistant_id=ASSISTANT_ID
    ))


@cl.on_message
async def main(message: cl.Message):
    user_message = message.content

    chat_logic = cl.user_session.get("chat_logic")
    response = chat_logic.process_message(user_message)

    # author "system" fa corrispondere il messaggio all'avatar in public/avatars/system.svg
    await cl.Message(
        author="system",
        content=response
    ).send()
