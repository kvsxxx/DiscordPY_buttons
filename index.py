import asyncio
from logging import warning
from botRequest import BotRequests
import discord
from discord.ext import commands
import ButtonsExt
import settings

client = commands.Bot(" ")

botRequests = BotRequests(settings.token)

@client.listen('on_connect')
async def on_ready():
    print("ready")
    # entry = client.ws.EventListener(event="INTERACTION_CREATE", predicate=lambda x: x, result=result, future=future)
    # self._dispatch_listeners.append(entry)
    await ButtonsExt.prepare(client, on_button_press)


    
@client.listen('on_message')
async def on_message(message: discord.Message):
    if(message.content.startswith("!btn")):
        (await ButtonsExt.Send(message.channel, "Was bin ich?", buttons=[
            ButtonsExt.Button("king", ButtonsExt.Colors.blurple, "richtig", True),
            ButtonsExt.Button("auch king", ButtonsExt.Colors.green, "richtig", inline=True),
            ButtonsExt.Button("nur cool", ButtonsExt.Colors.red, "falsch"),
            ButtonsExt.Button("blöd", ButtonsExt.Colors.grey, "xxx", disabled=True)]))

async def on_button_press(message: ButtonsExt.ResponseMessage):
    if message.pressedButton.Custom_ID == "richtig":
        await message.respond("richtig")
    elif message.pressedButton.Custom_ID == "falsch":
        await message.respond("falsch")

client.run(settings.token)