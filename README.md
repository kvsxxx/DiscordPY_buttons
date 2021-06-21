Note: This project won't be conntinued, but [we created](https://github.com/KusoRedsto/discord_py_buttons) a [pip package](https://pypi.org/project/discord-py-buttons/) with buttons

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

> Bei der Setup Funktion kann nach dem Client auch eine eigene Funktion angegeben werden, die ausgelöst wird, wenn ein Button gedrückt wird
> Wenn keine angegeben, wird einfach eine leere Response gesendet, damit nicht `Diese Interaktion ist fehlgeschlagen.` angezeigt wird
> Ansonsten wird zur funktion als argument ein `ButtonExt.RespondMessage` gesendet
> ```py
>     ...
>     await ButtonExt.setup(client, on_button)
> 
>
> async def on_button(message):
>     ...
> ```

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
async def on_button(button: ButtonExt.PressedButton, message: ButtonExt.ResponseMessage):
    await message.respond("Es wurde " + button.label + " gedrückt")
```

Nach der custom_id Filtern
```py
async def on_button(button: ButtonExt.PressedButton, message: ButtonExt.ResponseMessage):
    if(button.Custom_ID == "coolerButton"):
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
wait_for_press_any_withID(custom_id: str = None, check = None)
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

Beispiel Code gibt es [hier]("./index.py)

# Dokumentation


### Message

Enthält alles was `discord.Message` hat plus:

- buttons
    
    `List[Button]`

    Eine Liste aus Buttons die in der Nachricht sind

## Klassen

Alle Klassen in der Extension

### ResponseMessage

Enthält alles was `ButtonExt.Message` enthält plus:

- pressedButton

    ```py
    ButtonExt.PressedButton
    ```

    Der gedrückte Button

- acknowledge

    ```py
    function()
    ```

    Sendet eine "response", das die Interaction erhalten wurde, das ist das wo da steht "Denkt nach..."

- respond
    ```py
    function(content=None, *, embed: discord.Embed = None, file=None, files=None, buttons: List[Button] = None, ninjaMode = False)`
    ```
    Antwortet auf die Nachricht

    > Wenn Ninja Mode True ist, dann wird kein content gesendet, aber wird als fertig dings markiert

### Interaction

Eine Interaction Klasse

- ID
    ```py
    str
    ```
    Die Interaction ID

- Token
    ```py
    str
    ```
    Das Intearction Token

### Colors

Eine Klasse mit Farben für Buttons

- `Primary`, `blurple`
    ```py
    1
    ```
- `Secondary`, `grey`
    ```py
    2
    ```
- `Succes`, `green`
    ```py
    3
    ```
- `Danger`, `red`
    ```py
    4
    ```

### PressedButton

Ein Gedruckter Button

Enthält alles aus `Interaction` plus

- Custom_ID
    ```py
    str
    ```
    Die CustomID vom gedrückten Button

- Component_type
    ```py
    int
    ```
    Ehrlich... Keine Ahnung was das ist

### Button

#### Init

```py
label: str, color: int, customID: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False
```

- `label`

    Der Text der angezeigt wird für den Button

- `color`

    Die Farbe vom Button. Farben gibt es bei `ButtonExt.Colors`

- `customID`

    Eine CustomID mit dem der Button jederzeit identifiziert werden kann

- `inline`

    Ob der Button in einer Reihe angezeigt werden soll

- `Emoji`

    *noch* keine Ahnung

- `disabled`

    True wenn der Button nicht drückbar sein soll

#### Props

- type
    ```py
    int
    ```
    Der Typ (unwichtig)

- color
    ```py
    int
    ```
    Die Farbe

- custom_id
    ```py
    str
    ```
    Die Custom ID

- inline
    ```py
    bool
    ```
    Ob der Button inline ist

- emoji
    ```py
    ???
    ```
    Der Emoji

- disabled
    ```py
    bool
    ```
    Ob der Button nicht drückbar ist

### Linkbutton

#### Init

```py
label: str, url: str, inline: bool = False, emoji: discord.Emoji = None, disabled: bool = False
```

`label` - Der Text der angezeigt wird für den Button

`customID` - Eine CustomID mit dem der Button jederzeit identifiziert werden kann

`inline` - Ob der Button in einer Reihe angezeigt werden soll

`url` - Der Link der geöffnet wird wenn der Button gedrückt wird

`Emoji` - *noch* keine Ahnung

`disabled` True wenn der Button nicht drückbar sein soll

#### Props

- type 
    ```py
    int
    ```
    Der Typ (unwichtig)

- color
    ```py
    int
    ```
    Die Farbe

- custom_id
    ```py
    str
    ```
    Die Custom ID

- inline
    ```py
    bool
    ```
    Ob der Button inline ist

- emoji 
    ```py
    ???
    ```
    Der Emoji

- disabled
    ```py
    bool
    ```
    Ob der Button nicht drückbar ist

## Funktionen

Alle Funktionen in der Extension

### setup

```py
(_client: commands.Bot, _method = None)
```

**Coroutine**

Sendet eine Nachricht in einen Text Channel
(Modifiziert für buttons)

#### Parameter

```py
(commands.Bot) _client
```
Der Client (muss commands.Bot sein, wegen dem client.listen() Event)
```py
(function) _method
```
Die Funktion die ausgeführt werden soll wenn ein Button gedrückt wurde

Wenn keine Methode angegeben, wird automatisch eine leere Response gesendet damit keine Fehler aufkommen


### Send

```py
Send(channel: discord.TextChannel or str, content: str = None, *, tts: bool = False, embed: discord.Embed = None, file=None, files=None, 
    reference: discord.Message or int = None, delete_after=None, nonce=None, allowed_mentions=None, mention_author=None, buttons: List[Button] = None) -> Message
```

**Coroutine**

Sendet eine Nachricht in einen Text Channel
(Modifiziert für buttons)

#### Parameter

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

#### Exceptions
```py
Exception
```
Wird ausgelöst wenn die Nachricht ungültig ist

#### Rückgabe
```py
(ButtonExt.Message)
```
Die gesendete Nachricht


### wait_for_anybutton
```py
wait_for_anybutton(check = None)
```
**Coroutine**

Wartet bis irgendein Button auf irgendeiner Nachricht gedrückt wurde

#### Parameter


- check
    ```py
    function(PressedButton, ResponseMessage)
    ```
    Die Funktion die `True` zurück geben muss, damit das Ergebnis "gültig" ist

#### Rückgabe
```py
Tuple[PressedButton, ButtonExt.Message]
```
Der gedrückte Button und die Nachricht auf der der Button gedrückt wurde

### wait_for_press_anybutton_on
```py
wait_for_anybutton(message: ButtonExt.Message, check = None)
```
**Coroutine**

Wartet bis irgendein Button auf der Nachricht gedrückt wurde

#### Parameter

- message
    ```py
    Button.Ext.Message
    ```
    Die Nachricht auf der der Button gedrückt wird

- check
    ```py
    function(PressedButton, ResponseMessage)
    ```
    Die Funktion die `True` zurück geben muss, damit das Ergebnis "gültig" ist


#### Rückgabe
```py
Tuple[PressedButton, ButtonExt.Message]
```
Der gedrückte Button und die Nachricht auf der der Button gedrückt wurde

### wait_for_press_any_withID
```py
wait_for_anybutton(custom_id: str, check = None)
```
**Coroutine**

Wartet bis irgendein Button auf der Nachricht gedrückt wurde

#### Parameter

- custom_id
    ```py
    str
    ```
    Die CustomID die der gedrückte Button haben muss

- check
    ```py
    function(PressedButton, ResponseMessage)
    ```
    Die Funktion die `True` zurück geben muss, damit das Ergebnis "gültig" ist


#### Rückgabe
```py
Tuple[PressedButton, ButtonExt.Message]
```
Der gedrückte Button und die Nachricht auf der der Button gedrückt wurde

### wait_for_press_id_on
```py
wait_for_anybutton(message: ButtonExt.Message, custom_id: str, check = None)
```
**Coroutine**

Wartet bis ein Button mit einer bestimmten customID auf der Nachricht gedrückt wurde

#### Parameter

- custom_id
    ```py
    str
    ```
    Die CustomID die der gedrückte Button haben muss

- message
    ```py
    Button.Ext.Message
    ```
    Die Nachricht auf der der Button gedrückt wird

- check
    ```py
    function(PressedButton, ResponseMessage)
    ```
    Die Funktion die `True` zurück geben muss, damit das Ergebnis "gültig" ist


#### Rückgabe
```py
Tuple[PressedButton, ButtonExt.Message]
```
Der gedrückte Button und die Nachricht auf der der Button gedrückt wurde
