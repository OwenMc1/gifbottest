import os
import io

# Pillow and Discord imports may not resolve in-editor, ignore type warnings
from PIL import Image  # type: ignore
import discord  # type: ignore
from discord.ext import commands  # type: ignore
from discord import app_commands, File  # type: ignore

# Bot token (loaded from Replit Secret)
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if TOKEN is None:
    raise RuntimeError("DISCORD_BOT_TOKEN is not set in environment.")
# Strip any accidental whitespace
TOKEN = TOKEN.strip()
print(f"Loaded token: {TOKEN[:5]}... (length {len(TOKEN)})")

class GIFBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix='!', intents=intents)

    async def setup_hook(self):
        # Register the conversion cog and sync slash commands globally
        await self.add_cog(GIFConverter(self))
        await self.tree.sync()

async def convert_and_send(image: discord.Attachment, dest):
    try:
        img_bytes = await image.read()
        with Image.open(io.BytesIO(img_bytes)) as img:
            converted = img.convert('RGBA')
            buffer = io.BytesIO()
            converted.save(buffer, format='GIF')
            buffer.seek(0)
            gif_file = File(fp=buffer, filename=f"{os.path.splitext(image.filename)[0]}.gif")
            if hasattr(dest, 'followup'):
                await dest.followup.send(file=gif_file)
            else:
                await dest.send(file=gif_file)
    except Exception as e:
        error_msg = f"Failed to convert image to GIF: {e}"
        if hasattr(dest, 'followup'):
            await dest.followup.send(error_msg)
        else:
            await dest.send(error_msg)

class GIFConverter(commands.Cog):
    def __init__(self, bot: GIFBot):
        self.bot = bot

    @app_commands.command(name="gif", description="Convert an attached image to GIF format")
    @app_commands.describe(image="Image to convert")
    async def gif(self, interaction: discord.Interaction, image: discord.Attachment):
        await interaction.response.defer()
        await convert_and_send(image, interaction)

    @commands.command(name="gif", help="Convert an attached image to GIF format")
    async def gif_prefix(self, ctx: commands.Context):
        if not ctx.message.attachments:
            await ctx.send("Please attach an image to convert.")
            return
        image = ctx.message.attachments[0]
        async with ctx.typing():
            await convert_and_send(image, ctx)

if __name__ == '__main__':
    bot = GIFBot()
    bot.run(TOKEN)
