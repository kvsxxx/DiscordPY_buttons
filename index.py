from botRequest import BotRequests
import discord
import json
import ButtonMessage
import requests

client = discord.Client()

token = ""
botRequests = BotRequests(token)

@client.event
async def on_ready():
    print("ready")
@client.event
async def on_message(message):
    if(message.content.startswith("!btn")):
        args = [x[:-1] for x in message.content.split(' "')][1:]
        name = args[0]
        option1 = args[1]
        option2 = args[2]
        await ButtonMessage.SendButtonMessage(ButtonMessage.ButtonMessage(client, name, [{"type": 2, "label": option1, "style": 3, "custom_id": "click_one"}, {"type": 2, "label": option2, "style": 2, "custom_id": "click_two"}]), message.channel, test)


async def test(data):
    print(data)
    r = botRequests.POST(f"https://discord.com/api/v8/interactions/{data['id']}/{data['token']}/callback", {
            "type": 4,
            "data": {
                "content": "Du hast auf " + ("1" if(data["data"]["custom_id"] == "click_one") else "2") + " gedrückt!"
            }
    })


client.run(token)