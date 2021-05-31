import json
import discord
from botRequest import BotRequests

botRequests = BotRequests("")

class ButtonMessage(object):
    def __init__(self, client: discord.Client, content: str, buttons) -> None:
        self.content = content
        self.buttons = buttons
        self.client = client


async def SendButtonMessage(btnMsg: ButtonMessage, channel: discord.TextChannel, callback):
    r = botRequests.POST(f"https://discord.com/api/v8/channels/{channel.id}/messages", {
        "content": btnMsg.content,
        "components": [{ "type": 1, "components": btnMsg.buttons }]
    }).json()

    x = await btnMsg.client.ws.wait_for("INTERACTION_CREATE", lambda d: d["message"]["id"] == r["id"])
    await callback(x)
    # r = POST(f"https://discord.com/api/v8/interactions/{x['id']}/{x['token']}/callback", {
    #         "type": 4,
    #         "data": {
    #             "content": "Yee!"
    #         }
    # })