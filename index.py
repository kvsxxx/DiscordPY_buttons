import asyncio
from botRequest import BotRequests
import discord
import ButtonsExt
from discord.ext import commands

client = discord.Client()

token = "NzgyNjkyNTg4MDQ1NzI5ODAz.X8P5Rg.cb43KoT-G_gUIcln4I526V_2TYo"
botRequests = BotRequests(token)

@client.event
async def on_ready():
    print("ready")
    # entry = client.ws.EventListener(event="INTERACTION_CREATE", predicate=lambda x: x, result=result, future=future)
        # self._dispatch_listeners.append(entry)


@client.event
async def on_message(message: discord.Message):
    if(message.content.startswith("!btn")):
        await ButtonsExt.Send(client, message.channel, "yup", buttons=[
            ButtonsExt.Button("click me 1", 2, "testt")])

async def test(data):
    print(data)
    r = botRequests.POST(f"https://discord.com/api/v8/interactions/{data['id']}/{data['token']}/callback", {
            "type": 4,
            "data": {
                "content": "Du hast auf " + ("1" if(data["data"]["custom_id"] == "click_one") else "2") + " gedrückt!"
            }
    })


client.run(token)