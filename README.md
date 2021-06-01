# DiscordPY_buttons

Das hier ist eine uh Extension für `discord.py` damit Buttons funktionieren, hier sind... docs oder so?


## Setup

Erstmal sollte alles importiert werden dies das 

```py
import discord
from discord.ext import commands

import ButtonExt
```

Der Client sollte vom Typen `discord.ext.commands.Bot` sein, wegen dem `listen` event was benötigt wird

```py
client = commands.Bot(prefix=" ")
```

Dann sollte im `on_connect` Event die `setup` funktion ausgeführt werden, damit alle variablen die benötigt werden auch alle da sind

```py
@client.listen('on_connect')
async def on_connect():
    await ButtonExt.setup(client)
```

>>> Bei der Setup Funktion kann nach dem Client auch eine eigene Funktion angegeben werden, die ausgelöst wird, wenn ein Button gedrückt wird
>>> Wenn keine angegeben, wird einfach eine leere Response gesendet, damit nicht `Diese Interaktion ist fehlgeschlagen.` angezeigt wird
>>> Ansonsten wird zur funktion als argument ein `ButtonExt.RespondMessage` gesendet
>>> ```py
>>>     ...
>>>     await ButtonExt.setup(client, on_button)
>>> 
>>>
>>> async def on_button(message):
>>>     ...
>>> ```

## Buttons senden

Um Buttons zu senden, wird nur der TextChannel oder die ID benötigt

Die Funktion sieht wie folgt aus:

```py
Send(channel: discord.TextChannel or str, content: str = None, *, tts: bool = False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, delete_after=None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None)
```

Hier ein Beispiel mit dem `on_message` event

```py
@client.listen('on_message')
async def on_message(message):
    if message.content.startswitch("!btn"):
        await ButtonExt.Send(message.channel, "Was bin ich?", buttons=[
            ButtonExt.Button(label="drück mich", color=ButtonExt.Colors.blurple, customID="die_custom_id", inline=True),
            ButtonExt.LinkButton(label="links gibt es auch", url="htttps://discord.com", inline=True)
        ])
```

Es wird ein normaler Button und ein Button mit Link in den TextChannel gesendet

## Antworten

Jetzt gibt es zwei Möglichkeiten auf den Button zu antworten

### 1. Per on_button Event

Wenn am Anfang beim Setup eine Funktion eingetragen wurde, kann mit dieser der Button gefiltert und darauf geantwortet werden


Allgemeines Antworten:
```py
async def on_button(message: ButtonExt.ResponseMessage):
    await message.respond("Es wurde " + message.pressedButton.label + " gedrückt")
```

Nach der custom_id Filtern
```py
async def on_button(message: ButtonExt.ResponseMessage):
    if(message.pressedButton.Custom_ID == "coolerButton"):
        await message.respond("du hast also auf einen der coolen Buttons gedrückt hohoo")
```

### 2. Warten bis zur Antwort

Es gibt insgesamt 4 Funktionen zum warten auf eine Antwort

```py
wait_for_anybutton(check = None)
```
Wartet bis irgendein Button auf irgendeiner Nachricht gedrückt wird

```py
wait_for_press_anybutton_on(message: discord.Message, check = None)
```
Wartet bis irgend ein Button auf der angegeben Nachricht gedrückt wurde

```py
wait_for_press_on_id(custom_id: str = None, check = None)
```
Wartet bis ein Button mit der angegeben *custom_id* auf irgendeiner Nachricht gedrückt wurde

```py
wait_for_press_id_on(message: discord.Message, custom_id: str, check = None)
```
Wartet bist ein Button mit der angegebenen custom_id auf der angegebenen Nachricht gedrückt wurde


Check ist eine Funktion zum Filtern

Beispiel:
```py
wait_for_anybutton(check = lambda btn, msg: btn.label == "ein text")
```