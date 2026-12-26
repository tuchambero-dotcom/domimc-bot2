import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import discord
from discord.ext import commands
from discord import ui


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online!")

    def log_message(self, *args):
        pass


def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


keep_alive()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ── Identidad visual (Ámbar / Dorado #F59E0B) ────────────────────────────────
COLOR_AMBAR = discord.Color.from_rgb(245, 158, 11)
COLOR_PELIGRO = discord.Color.from_rgb(217, 119, 6)

CATEGORIA_ID = 0
ROL_MIEMBRO = "Miembro"
CANAL_BIENVENIDAS_ID = 1581687608042463445

# IDs de canales para menciones clicables en la bienvenida
CANAL_REGLAS_ID = 1581686244532822187
CANAL_TICKETS_ID = 1581687345814700112
CANAL_GENERAL_ID = 1581684596406493248

# Pega aquí el formato completo: "<:controlip:ID>", "<:cable1:ID>", "<:celular:ID>"
EMOJI_IP_JAVA = "<:controlip:0>"
EMOJI_IP_BEDROCK = "<:cable1:0>"
EMOJI_PUERTO = "<:celular:0>"

# URL directa de imagen (PNG/JPG) para el banner inferior (opcional)
BANNER_BIENVENIDAS_URL = ""
TIENDA_URL = ""
MODALIDAD_PRINCIPAL = "FullPvP"
ESTADO_BOT = "midasmc.holy.gg • FullPvP"


def formato_canal(guild: discord.Guild, canal_id: int, fallback: str) -> str:
    if canal_id:
        canal = guild.get_channel(canal_id)
        if canal:
            return canal.mention
        return f"<#{canal_id}>"
    canal = discord.utils.get(guild.text_channels, name=fallback)
    return canal.mention if canal else f"#{fallback}"


def resolver_emoji(guild: discord.Guild, valor: str) -> str:
    valor = valor.strip()
    if valor.startswith("<") and valor.endswith(">") and not valor.endswith(":0>"):
        return valor
    nombre = valor.strip("<>").split(":")[1] if ":" in valor else valor.strip(":")
    emoji = discord.utils.get(guild.emojis, name=nombre)
    if emoji:
        return str(emoji)
    return f":{nombre}:"


def embed_base(guild: discord.Guild | None, titulo: str | None = None, descripcion: str | None = None) -> discord.Embed:
    embed = discord.Embed(title=titulo, description=descripcion, color=COLOR_AMBAR)
    icon_url = guild.icon.url if guild and guild.icon else None
    embed.set_author(name="ᴍɪᴅᴀꜱᴍᴄ ɴᴇᴛᴡᴏʀᴋ", icon_url=icon_url)
    embed.set_footer(text=f"MidasMC • {MODALIDAD_PRINCIPAL}")
    return embed


class RolMiembro(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(
        label="Obtener rol Miembro",
        emoji="✦",
        style=discord.ButtonStyle.secondary,
        custom_id="rol_miembro",
    )
    async def dar_rol(self, interaction: discord.Interaction, button: ui.Button):
        rol = discord.utils.get(interaction.guild.roles, name=ROL_MIEMBRO)
        if not rol:
            await interaction.response.send_message(
                "No encontré el rol **Miembro**. Avisa a un administrador.",
                ephemeral=True,
            )
            return
        if rol in interaction.user.roles:
            await interaction.response.send_message(
                "Ya tienes el rol **Miembro** asignado.",
                ephemeral=True,
            )
            return
        await interaction.user.add_roles(rol)
        await interaction.response.send_message(
            "Listo. Ya tienes el rol **Miembro** en **MidasMC**.",
            ephemeral=True,
        )


@bot.command()
async def verificar(ctx):
    embed = embed_base(
        ctx.guild,
        titulo="ᴠᴇʀɪꜰɪᴄᴀᴄɪóɴ • ᴍɪᴅᴀꜱᴍᴄ",
        description=(
            "Pulsa el botón inferior para recibir el rol **Miembro** "
            "y desbloquear el acceso completo al servidor."
        ),
    )
    await ctx.send(embed=embed, view=RolMiembro())


class CerrarTicket(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(
        label="Cerrar Ticket",
        emoji="✖",
        style=discord.ButtonStyle.danger,
        custom_id="cerrar_ticket",
    )
    async def cerrar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("Cerrando ticket...", ephemeral=True)
        await interaction.channel.delete()


async def crear_ticket(interaction, tipo, titulo, descripcion, color=COLOR_AMBAR):
    guild = interaction.guild
    categoria = guild.get_channel(CATEGORIA_ID) if CATEGORIA_ID != 0 else None
    overwrites = {
        guild.default_role: discord.PermissionOverwrite
