#!/usr/bin/env python3
import discord
from discord import app_commands
import logging
import aiofiles
import os
from datetime import timedelta
from datetime import datetime as datetime_dt
import pdb
from rich.traceback import install
from dotenv import load_dotenv

# required pip installs: pip install discord dotenv aiofiles rich


load_dotenv()

install(show_locals=True) # Enable rich traceback

# Globals

global DEV_ID
DEV_ID = '262687596642041856'

default_duration = 60
TIMEOUT_DURATION = timedelta(minutes=default_duration) # for banned word timeout

needed_intents = discord.Intents.default()
needed_intents.message_content = True
needed_intents.members = True
client = discord.Client(intents=needed_intents)
tree = app_commands.CommandTree(client)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

log_path = os.path.join("main_logs", "bot.log")
os.makedirs(os.path.dirname(log_path), exist_ok=True)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
file_handler = logging.FileHandler(log_path)
file_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)
logger.addHandler(console_handler)
logger.addHandler(file_handler)

@client.event
async def on_ready():
    client.start_time = datetime_dt.now() # type: ignore
    await tree.sync()

    await client.change_presence(
        status=discord.Status.online,
        activity=discord.Game("Status!")
    )
    logger.debug("Got to end of on_ready")



@client.event
async def on_message(message):
    if message.author == client.user:
        return

@tree.command(name="echo")
async def echomode(interaction, msg: str, file: discord.Attachment | None = None, user: discord.User | None = None, vc: bool = False):
    if interaction.user.id != 262687596642041856:
        await interaction.response.send_message("Permission not granted lmao", ephemeral=True)
        return

    if file:
        filename = file.filename
        file_content = await file.read()
        async with aiofiles.open(filename, "wb") as f:
            await f.write(file_content)
    
        # await interaction.response.send_message(msg, file=discord.File(f"file.{ext}"))
        await interaction.response.send_message("Done!", ephemeral=True)
        if not user:
            await interaction.channel.send(msg, file=discord.File(filename))
        else:
            await user.send(msg, file=discord.File(filename))
    else:
        # await interaction.response.send_message(msg)
        await interaction.response.send_message("Done!", ephemeral=True)
        if not user:
            await interaction.channel.send(msg)
        else:
            await user.send(msg)
    

if __name__ == '__main__':
    logger.debug("Starting bot")

    try:    
        client.run(os.getenv("discord_api_key",""))
    except Exception as e:
        logger.error(f"Error running bot: {e}", exc_info=True)
        if os.getenv("pdb_postmortem") == "True":
            pdb.post_mortem()
