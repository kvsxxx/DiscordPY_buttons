import discord
import asyncio
from discord.ext import commands, tasks
from typing import List
from botRequest import BotRequests
import settings

botRequests = BotRequests(settings.token)

method = None
client: commands.Bot = None

async def prepare(_client, _method):
    global method, client
    method = _method
    client = _client

    @client.listen('on_ready')
    async def waitFor_interactionCreate():
        data = await client.ws.wait_for('INTERACTION_CREATE', lambda x: x)
        await method(await GetButtonMessage(data, response=True))
        await waitFor_interactionCreate()


#region ButtonSending
class Colors:
    Primary = blurple = 1
    Secondary = grey = 2
    Succes = green = 3
    Danger = red = 4

class Button(object):
    def __init__(self, label: str, color: int, customID: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False) -> None:
        self.type = 2
        self.label = label
        self.color = color
        self.custom_id = customID
        self.inline = inline
        self.emoji = emoji
        self.disabled = disabled
        
        self._button = {
            "type": self.type,
            "label": self.label,
            "style": self.color,
            "custom_id": self.custom_id,
            "disabled": self.disabled,
        }
        if emoji:
            self._button |= {"emoji": {
                "id": emoji.id,
                "name": emoji.name,
                "roles": emoji._roles,
                "user": {
                    "username": emoji.user.name,
                    "discriminator": emoji.user.discriminator,
                    "id": emoji.user.id,
                    "avatar": emoji.user.avatar,
                    "public_flags": emoji.user._public_flags
                },
                "require_colons": emoji.require_colons,
                "managed": emoji.managed,
                "animated": emoji.animated,
                "available": emoji.available
            }}
    def from_data(data):
        return Button(
            data["label"], int(data["style"]), data["custom_id"], False, disabled=bool(data["disabled"]) if "disabled" in data else None
        )

class LinkButton(Button):
    def __init__(self, label: str, url: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False) -> None:
        super().__init__(label, 5, "", inline=inline, emoji=emoji, disabled=disabled)
        self.url = url

        del self._button["custom_id"]
        del self.custom_id

        self._button |= {
            "url": self.url,
        }
    def from_data(data):
        return LinkButton(data["label"], data["url"], False, disabled=data["disabled"])
#endregion

#region tools
class Interaction(object):
    def __init__(self, data) -> None:
        self._data = data
    @property
    def ID(self):
        return self._data["id"]
    @property
    def Token(self):
        return self._data["token"]
#endregion

async def GetButtonMessage(data: dict, response = False):
    channel = await client.fetch_channel(data["channel_id"])
    if response:
        return ResponseMessage(channel=channel, data=data)
    else:
        return Message(channel=channel, data=data)

    return message


class Message(discord.Message):
    def __init__(self, *, channel, data):
        super().__init__(state=client._connection, channel=channel, data=data)
        self.buttons: List[Button] = []
        
        if len(data["components"]) > 1:
            for componentWrapper in data["components"]:
                for btn in componentWrapper["components"]:
                    self.buttons.append(Button.from_data(btn) if not "url" in btn else LinkButton.from_data(btn))
        else:
            self.buttons.append(Button.from_data(data["components"][0]["components"]) if not "url" in data["components"][0]["components"] else LinkButton.from_data(data["components"][0]["components"]))

class ResponseMessage(Message):
    def __init__(self, *, channel, data):
        super().__init__(channel=channel, data=data["message"])

        for x in self.buttons:
            if hasattr(x, 'custom_id') and x.custom_id == data["data"]["custom_id"]:
                self.pressedButton = PressedButton(data)


    async def acknowledge(self):
        r = botRequests.POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 5
            })

    async def respond(self, content=None, *, embed: discord.Embed = None, file=None, files=None, buttons: List[Button] = None, silent = False):
        r = None
        if silent:
            r = botRequests.POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 6
            })
        else:
            json = MessageToApiJSON(content = content, embed=embed, file=file, files=files, buttons=buttons)
            if "embed" in json:
                json["embeds"] = [json["embed"]]
                del json["embed"]
                
            r = botRequests.POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 4,
                "data": json
            })
        if r.status_code == 400:
            raise Exception(r.text)

def MessageToApiJSON(content=None, *, tts=False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None):
    
    json = {}
    if tts:
        json |= { "tts": tts }
    if nonce:
        json |= { "nonce": nonce }
    if allowed_mentions:
        json |= { "mentions": allowed_mentions }

    #region content
    if content:
        json |= { "content": content }
    #endregion content
    #region embed
    if embed:
        embedJSON = {"embed": {"type": "rich"} }

        if embed.title:
            embedJSON["embed"] |= embedJSON["embed"] | {"title": embed.title}
        if embed.description:
            embedJSON["embed"] |= {"description": embed.description}
        if embed.url:
            embedJSON["embed"] |= {"url": embed.url}
        if embed.timestamp:
            embedJSON["embed"] |= {"timestamp": embed._timestamp}
        if embed.color:
            embedJSON["embed"] |= {"color": embed._colour.value}
        if embed.footer:
            embedJSON["embed"] |= {"footer": embed._footer}
        if embed.image:
            embedJSON["embed"] |= {"image": embed._image}
        if embed.thumbnail:
            embedJSON["embed"] |= {"thumbnail": embed._thumbnail} 
        if embed.video:
            embedJSON["embed"] |= {"video": embed.video}
        if embed.provider:
            embedJSON["embed"] |= {"provider": embed.provider}
        if embed.author:
            embedJSON["embed"] |= {"author": embed._author}
        if embed.fields:
            embedJSON["embed"] |= {"fields": embed._fields}
        if embed.thumbnail:
            embedJSON["embed"] |= {"thumbnail": embed._thumbnail}

        json = json | embedJSON
    #endregion
    #region reference
    if reference:
        json |= {"message_reference": {"message_id": reference.id if type(reference) == discord.Message else reference}}
    #endregion
    #region buttons
    if buttons:
        componentsJSON = {"components": []}
        
        wrapperButtons: List[List[Button]] = []
        currentLineButtons: List[Button] = []

        if len(buttons) > 1:
            for btn in buttons:
                if(len(currentLineButtons) > 5):
                    raise Exception("Es dürfen maximal 5 Buttons in einer Reihe sein!")
                if btn.inline:
                    currentLineButtons.append(btn)
                else:
                    if(len(currentLineButtons) > 0):
                        wrapperButtons.append(currentLineButtons)
                    wrapperButtons.append([btn])
                    currentLineButtons = []
            if(len(currentLineButtons) > 0):
                wrapperButtons.append(currentLineButtons)
        else:
            wrapperButtons.append([buttons[0]])

        for lineButtons in wrapperButtons:
            lineButtons: List[Button] = lineButtons
            componentsJSON["components"].append({"type": 1, "components": [x._button for x in lineButtons]})

        json |= componentsJSON
    #endregion buttons
    return json

class PressedButton(Interaction):
    def __init__(self, data) -> None:
        super().__init__(data)

    @property
    def Custom_ID(self):
        return self._data["data"]["custom_id"]
    @property
    def Component_type():
        data["data"]["component_type"]




async def Send(channel: discord.TextChannel, content=None, *, tts=False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, delete_after=None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None):
    r = botRequests.POST(f"https://discord.com/api/v8/channels/{channel.id}/messages", MessageToApiJSON(content=content, tts=tts, embed=embed, file=file, files=files, 
        reference=reference, nonce=nonce, allowed_mentions=allowed_mentions, mention_author=mention_author, buttons=buttons))

    if(r.status_code == 400):
        raise Exception(r.text)

    return await GetButtonMessage(r.json())