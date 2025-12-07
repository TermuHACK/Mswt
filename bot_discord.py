import discord
from discord.ext import commands
import asyncio
import psutil
import config

async def run_discord():
    intents = discord.Intents.default()
    intents.message_content = True
    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        print(f"[DISCORD] Logged in as {bot.user.name}")

    @bot.check
    async def check_auth(ctx):
        if ctx.author.name == config.DISCORD_OWNER:
            return True
        await ctx.send("⛔ Access Denied")
        return False

    @bot.command()
    async def stat(ctx):
        await ctx.send(f"CPU: {psutil.cpu_percent()}% | RAM: {psutil.virtual_memory().percent}%")

    @bot.command()
    async def sh(ctx, *, cmd: str = None):
        if not cmd:
            return await ctx.send("Usage: !sh <command>")
        msg = await ctx.send("⏳...")
        proc = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        stdout, _ = await proc.communicate()
        out = stdout.decode(errors="replace")
        if len(out) > 1900:
            await ctx.send("Output too long")
        else:
            await msg.edit(content=f"```bash\n{out}\n```")

    await bot.start(config.DISCORD_TOKEN)
