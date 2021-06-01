import discord
from discord.ext import tasks
from typing import List
from botRequest import BotRequests

botRequests = BotRequests("NzgyNjkyNTg4MDQ1NzI5ODAz.X8P5Rg.cb43KoT-G_gUIcln4I526V_2TYo")

class ButtonColors:
    Primary = blurple = 1
    Secondary = grey = 2
    Succes = green = 3
    Danger = red = 4

class Button(object):
    def __init__(self, label: str, style: int, customID: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False) -> None:
        self.type = 2
        self.label = label
        self.style = style
        self.custom_id = customID
        self.inline = inline
        self.emoji = emoji
        self.disabled = disabled
        
        self._button = {
            "type": self.type,
            "label": self.label,
            "style": self.style,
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

class LinkButton(Button):
    def __init__(self, label: str, url: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False) -> None:
        super().__init__(label, 5, "", inline=inline, emoji=emoji, disabled=disabled)
        self.url = url

        del self._button["custom_id"]
        del self.custom_id

        self._button |= {
            "url": self.url,
        }

class PressedButton(object):
    def __init__(self, data) -> None:
        self.ID = data[""]

# async def wait_for_buttonPress(client: discord.Client, buttonSend: SendButton, check):
#     await client.ws.wait_for("INTERACTION_CREATE", lambda data: data["message"]["id"] == "")

# async def wait_for_messageButtons_press(client: discord.Client, message: discord.Message, check):
#     pass
        
async def Send(client: discord.Client, channel: discord.TextChannel, content=None, *, tts=False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, delete_after=None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None):
    json = {
        "tts": tts,
        "nonce": nonce,
        "mentions": allowed_mentions
    }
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
            wrapperButtons.append(currentLineButtons)
        else:
            wrapperButtons.append([buttons[0]])

        for lineButtons in wrapperButtons:
            lineButtons: List[Button] = lineButtons
            componentsJSON["components"].append({"type": 1, "components": [x._button for x in lineButtons]})

        json |= componentsJSON
    #endregion buttons
    print(botRequests.POST(f"https://discord.com/api/v8/channels/{channel.id}/messages", json).text)
    


async def SendButtonMessage(btnMsg, channel: discord.TextChannel, callback):
    r = botRequests.POST(f"https://discord.com/api/v8/channels/{channel.id}/messages", {
        "content": btnMsg.content,
        "components": [{ "type": 1, "components": btnMsg.buttons }]
    }).json()

    x = await btnMsg.client.ws.wait_for("INTERACTION_CREATE", lambda d: d["message"]["id"] == r["id"])
    await callback(x)