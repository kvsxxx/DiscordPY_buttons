import asyncio
import discord
from discord.ext import commands
import ButtonExt
import settings

client = commands.Bot(" ")


@client.listen('on_ready')
async def on_ready():
    print("ready")
    await ButtonExt.setup(client)


    
@client.listen('on_message')
async def on_message(message: discord.Message):
    if(message.content.startswith("!btn")):
        x = await ButtonExt.Send(message.channel, "Was bin ich?", buttons=[
            ButtonExt.Button(label="drück mich", color=ButtonExt.Colors.blurple, customID="cuhler_button", inline=True),
            ButtonExt.LinkButton(label="links gibt es auch", url="https://discord.com", inline=True)
        ])
        btn, msg = await ButtonExt.wait_for_press_id_on(x, "cuhler_button")
        await msg.respond("ok bro, du hast das richtige gewählt")

async def on_button_press(pressedButton: ButtonExt.PressedButton, message: ButtonExt.ResponseMessage):
   await message.respond(f"Du hast '{pressedButton.button.label}' gedrückt")

client.run(settings.token)