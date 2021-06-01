import discord
import requests
from discord.ext import commands
from typing import Coroutine, List, Tuple


method = None
client: commands.Bot = None


#region Request
def POST(url, data):
    return requests.post(url,
        json=data, headers={"Authorization": f"Bot {client.http.token}"})
def GET(url):
    return requests.get(url,
        headers={"Authorization": f"Bot {client.http.token}"})
def DELETE(url):
    return requests.delete(url,
        headers={"Authorization": f"Bot {client.http.token}"})
#endregion


async def setup(_client: commands.Bot, _method = None):
    #region
    """Bereitet das ganze Button Zeugs vor
    
    Parameter
    ----------------
    ```py
    (commands.Bot) _client
    ```
    Der Client (muss commands.Bot sein, wegen dem client.listen() Event)
    ```py
    (function) _method(PressedButton, ButtonExt.Message)
    ```
    Die Funktion die ausgeführt werden soll wenn ein Button gedrückt wurde

    Wenn keine Methode angegeben, wird automatisch eine leere Response gesendet damit keine Fehler aufkommen
    """
    #endregion
    global method, client, botRequests
    method = _method
    client = _client

    @client.listen('on_ready')
    async def waitFor_interactionCreate():
        data = await client.ws.wait_for('INTERACTION_CREATE', lambda x: x)
        if method != None:
            msg = await GetButtonMessage(data, response=True)
            await method(msg.pressedButton, msg)
        else:
            await (await GetButtonMessage(data, response=True)).respond(ninjaMode=True)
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
            data["label"], int(data["style"]), data["custom_id"], False, disabled=data["disabled"] if "disabled" in data else None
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
        return LinkButton(data["label"], data["url"], False, disabled=data["disabled"] if "disabled" in data else False)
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
    """Parst Raw JSON Daten zu einer ButtonMessage um 
    
    Parameter
    ----------------
    ```py
    (dict) data
    ```
    Die Daten die geparset werden sollen
    ```py
    (bool) response
    ```
    Ob es eine `ResponseMessage` sein soll oder nur eine "normale" `ButtonExt.Message` 
    Standartmäßig: `False`
    
    
    Rückgabe
    ----------------
    ```py
    ([type])
    ```
    [description]
    """
    channel = await client.fetch_channel(data["channel_id"])
    if response:
        return ResponseMessage(channel=channel, data=data)
    else:
        return Message(channel=channel, data=data)


class Message(discord.Message):
    def __init__(self, *, channel, data):
        #region
        """
        Ein modifiziertes `discord.Message` Objekt angepasst für Buttons

        - `List[Button]` buttons
        """
        #endregion
        super().__init__(state=client._connection, channel=channel, data=data)
        self.buttons: List[Button] = []
        
        if len(data["components"]) > 1:
            for componentWrapper in data["components"]:
                for btn in componentWrapper["components"]:
                    self.buttons.append(Button.from_data(btn) if not "url" in btn else LinkButton.from_data(btn))
        if len(data["components"][0]["components"]) > 1:
            for btn in data["components"][0]["components"]:
                self.buttons.append(Button.from_data(btn) if not "url" in btn else LinkButton.from_data(btn))
        else:
            self.buttons.append(Button.from_data(data["components"][0]["components"]) if not "url" in data["components"][0]["components"] else LinkButton.from_data(data["components"][0]["components"]))

class ResponseMessage(Message):
    def __init__(self, *, channel, data):
        #region
        """
        Ein modifiziertes `ButtonExt.Message` Objekt mit extra Funktionen angepasst für die Interaktion:

        #### Sollte nicht initializiert werden müssen

        - `(function)` acknowledge
        - `(function)` respond
        - `(List[Button])` buttons
        - `(PressedButton)` pressedButton
        """
        #endregion
        super().__init__(channel=channel, data=data["message"])

        for x in self.buttons:
            if hasattr(x, 'custom_id') and x.custom_id == data["data"]["custom_id"]:
                self.pressedButton = PressedButton(data, x)


    async def acknowledge(self):
        #region
        """Bestätigt den Empfang von der Interaktion
        
        Sinnvoll wenn nicht in kurzer Zeit geantwortet werden kann und der Bot etwas länger braucht
        
        """
        #endregion
        r = POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 5
            })

    async def respond(self, content=None, *, embed: discord.Embed = None, file=None, files=None, buttons: List[Button] = None, ninjaMode = False):
        #region
        """Antwortet auf die Interaktion
        
        Parameter
        ----------------
        ```py
        (str) content
        ```
        Der Text Content von der Nachricht
        Standartmäßig: `None`
        ```py
        (discord.Embed) embed
        ```
        Das Embed für die Nachricht
        Standartmäßig: `None`
        ```py
        ([type]) file
        ```
        Die Datei die angehangen werden soll
        Standartmäßig: `None`
        ```py
        ([type]) files
        ```
        Die Dateien die angehangen werden sollen
        Standartmäßig: `None`
        ```py
        (List[Button]) buttons
        ```
        Die Buttons für die Nachricht
        Standartmäßig: `None`
        ```py
        (bool) ninjaMode
        ```
        Wenn `True`, dann wird eine leere Response gesendet (kein Text kein gar nicht, ganz leise wie ein Ninja (•_•))
        Standartmäßig: `False`
        
        Exceptions
        ----------------
        ```py
        Exception
        ```
        WIrd ausgelöst wenn die Nachricht ungültig ist
        
        """
        #endregion
        r = None
        if ninjaMode:
            r = POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 6
            })
        else:
            json = MessageToApiJSON(content = content, embed=embed, file=file, files=files, buttons=buttons)
            if "embed" in json:
                json["embeds"] = [json["embed"]]
                del json["embed"]

            r = POST(f"https://discord.com/api/v8/interactions/{self.pressedButton.ID}/{self.pressedButton.Token}/callback", {
                "type": 4,
                "data": json
            })
        if r.status_code == 400:
            raise Exception(r.text)

def MessageToApiJSON(content=None, *, tts=False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None) -> dict:
    """Konvertiert eine `send` Funktion zu JSO
    
    Exceptions
    ----------------
    ```py
    Exception
    ```
    Wird ausgelöst wenn die Nachricht ungültig ist
    
    Rückgabe
    ----------------
    ```py
    (dict)
    ```
    Die umgewandelten JSON Daten
    """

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
    def __init__(self, data, button = None) -> None:
        #region
        """Ein neuer gedrückter Button

        #### Sollte nicht initialisiert werden müssen
        
        Parameter
        ----------------
        ```py
        (dict) data
        ```
        Die Daten zum initialisieren
        ```py
        (Button) button
        ```
        [descriptionDer Button
        Standartmäßig: `None`
        """
        #endregion
        super().__init__(data)
        if(button):
            self.button: Button = button

    @property
    def Custom_ID(self):
        return self._data["data"]["custom_id"]
    @property
    def Component_type(self):
        return self.data["data"]["component_type"]




async def Send(channel: discord.TextChannel or str, content: str = None, *, tts: bool = False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, delete_after=None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None) -> Message:
    #region
    """Sendet eine Nachricht in einen Text Channel
    (Modifiziert für buttons)

    Parameter
    ----------------
    ```py
    (discord.TextChannel or str) channel
    ```
    Der Textchannel oder die ID vom Channel in den die Nachricht geschickt werden soll 
    ```py
    (str) content
    ```
    Der Textcontent von der Nachricht
    Standartmäßig: `None`
    ```py
    (bool) tts
    ```
    Ob die Nachricht als TTS Nachricht gesehen werden soll
    Standartmäßig: `False`
    ```py
    (discord.Embed) embed
    ```
    Das Discord Embed für die Nachricht das gesendet werden soll
    Standartmäßig: `None`
    ```py
    ([type]) file
    ```
    Die Datei die gesendet werden soll
    Standartmäßig: `None`
    ```py
    ([type]) files
    ```
    Die Dateien die angehangen werden sollen
    Standartmäßig: `None`
    ```py
    (discord.Message or int) reference
    ```
    Die Nachricht die erwähnt werden soll
    Standartmäßig: `None`
    ```py
    ([type]) delete_after
    ```
    Nach wieviel Sekunden die Nachricht gelöscht werden soll
    Standartmäßig: `None`
    ```py
    ([type]) nonce
    ```
    Keine Ahnung
    Standartmäßig: `None`
    ```py
    ([type]) allowed_mentions
    ```
    Welche Erwähnungen erlaubt werden sollen 
    Standartmäßig: `None`
    ```py
    ([type]) mention_author
    ```
    Ob der Author erwähnt werden soll oder so
    Standartmäßig: `None`
    ```py
    (List[Button]) buttons
    ```
    Die Buttons in der Nachricht
    Standartmäßig: `None`
    
    Exceptions
    ----------------
    ```py
    Exception
    ```
    Wird ausgelöst wenn die Nachricht ungültig ist
    
    Rückgabe
    ----------------
    ```py
    (ButtonExt.Message)
    ```
    Die gesendete Nachricht
    """
    #endregion

    r = POST(f"https://discord.com/api/v8/channels/{channel.id if type(channel) == discord.TextChannel else channel}/messages", MessageToApiJSON(content=content, tts=tts, embed=embed, file=file, files=files, 
        reference=reference, nonce=nonce, allowed_mentions=allowed_mentions, mention_author=mention_author, buttons=buttons))

    if(r.status_code == 400):
        raise Exception(r.text)

    return await GetButtonMessage(r.json())

#region wait_for
async def wait_for_anybutton(check = None) -> Coroutine[Tuple[PressedButton, Message], None, None]:
    #region
    """Wartet bis irgendein Button auf irgendeiner Nachricht gedrückt wurde
    
    Parameter
    ----------------
    ```py
    (function) check
    ```
    Eine Funktion die Bedingungen überprüft und `True` zurück geben soll wenn die Bedingungen eintreffen 
    Standartmäßig: `None`
    
    
    Rückgabe
    ----------------
    ```py
    (Coroutine[Tuple[PressedButton, Message]])
    ```
    Der gedrückte Button und die Nachricht auf dem der Button gedrückt wurde
    """
    #endregion
    data = await client.ws.wait_for('INTERACTION_CREATE', lambda x: "custom_id" in x["data"] and x["data"]["component_type"] == 2)
    msg: ResponseMessage = await GetButtonMessage(data, response=True)

    if check != None and check(msg.pressedButton, msg):
        return (msg.pressedButton, msg)
    else:
        return await wait_for_anybutton(check)
  
async def wait_for_press_anybutton_on(message: Message, check = None) -> Coroutine[Tuple[PressedButton, Message], None, None]:
    #region
    """Wartet bist irgendeinbutton auf einer Nachricht gedrückt wird
    
    Parameter
    ----------------
    ```py
    (BbuttonExt.Message) message
    ```
    Die Nachricht auf der irgendein Button gedrückt wird
    ```py
    (function) check
    ```
    Der Check
    Standartmäßig: `None`
    
    
    Rückgabe
    ----------------
    ```py
    (Coroutine[Tuple[PressedButton, Message], None, None])
    ```
    Der gedrückte Button und die Nachricht
    """
    #endregion
    btn, msg = await wait_for_anybutton(check=lambda btn, msg: msg.id == message.id)

    if check != None and check(btn, msg):
        return (btn, msg)
    else:
        return (btn, msg)
    
async def wait_for_press_any_withID(custom_id: str = None, check = None) -> Coroutine[Tuple[PressedButton, Message], None, None]:
    #region
    """Wartet auf einen Druck von einem Button auf irgendeiner Nachricht mit einer bestimmten customID
    
    Parameter
    ----------------
    ```py
    (str) custom_id
    ```
    Die CustomID vom Button auf dessen Druck gewarten werden soll
    Standartmäßig: `None`
    ```py
    (function) check
    ```
    Die Checkfunktion
    Standartmäßig: `None`
    
    
    Rückgabe
    ----------------
    ```py
    (Coroutine[Tuple[PressedButton, Message]])
    ```
    Der gedrückte Button und die zugehörige Nachricht
    """
    #endregion
    btn, msg = await wait_for_anybutton(check=lambda btn, msg: btn.Custom_ID == custom_id)

    if check != None and check(btn, msg):
        return (btn, msg)
    else:
        return (btn, msg)

async def wait_for_press_id_on(message: Message, custom_id: str, check = None) -> Coroutine[Tuple[PressedButton, Message], None, None]:
    #region
    """Wartet bis ein Button mit der CustomID auf der Nachricht gedrückt wurde
    
    Parameter
    ----------------
    ```py
    (ButtonExt.Message) message
    ```
    Die Nachricht auf der auf die Auslösung vom Button gewarten werden soll  
    ```py
    (str) custom_id
    ```
    Die customID vom Button auf dessen Auslösung gewartet werden soll
    ```py
    (function) check
    ```
    Die Check Funktion die alles filtert
    Standartmäßig: `None`
    
    
    Rückgabe
    ----------------
    ```py
    ([Coroutine[Tuple[PressedButton, Message]])
    ```
    Der gedrückte Button und die Nachricht vom gedrückten Button
    """
    #endregion
    btn, msg = await wait_for_anybutton(check=lambda btn, msg: msg.id == message.id and btn.Custom_ID == custom_id)

    if check != None and check(btn, msg):
        return (btn, msg)
    else:
        return (btn, msg)
#endregion