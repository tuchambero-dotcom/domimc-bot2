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
ESTADO_BOT = "midasmc.holy.gg • 1.20 - 1.21"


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
    embed.set_footer(text="MidasMC • Bot Oficial")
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
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(
            view_channel=True, send_messages=True, read_message_history=True
        ),
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True),
    }
    canal = await guild.create_text_channel(
        name=f"{tipo}-{interaction.user.name}",
        overwrites=overwrites,
        category=categoria,
    )
    embed = discord.Embed(title=titulo, description=f"> {descripcion.replace(chr(10), chr(10) + '> ')}", color=color)
    embed.set_author(name="ᴍɪᴅᴀꜱᴍᴄ • ꜱᴏᴘᴏʀᴛᴇ", icon_url=guild.icon.url if guild.icon else None)
    embed.add_field(name="Miembro", value=interaction.user.mention, inline=True)
    embed.add_field(name="Categoría", value=f"`{tipo}`", inline=True)
    embed.set_footer(text="MidasMC • Usa el botón para cerrar al terminar")
    await canal.send(embed=embed, view=CerrarTicket())
    await interaction.response.send_message(f"Ticket creado en {canal.mention}.", ephemeral=True)


class PanelTickets(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Reportar Jugador", emoji="🛡️", style=discord.ButtonStyle.secondary, custom_id="ticket_reportar")
    async def reportar(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "reporte",
            "🛡️ Reporte de Jugador",
            "Escribe aquí:\n1. Nombre del jugador\n2. Qué ocurrió\n3. Pruebas (capturas / video)\n4. Fecha y hora",
            COLOR_PELIGRO,
        )

    @ui.button(label="Apelación", emoji="⚖️", style=discord.ButtonStyle.secondary, custom_id="ticket_apelacion")
    async def apelacion(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "apelacion",
            "⚖️ Apelación de Sanción",
            "Escribe aquí:\n1. Tu nick en Minecraft\n2. Motivo de la sanción\n3. Por qué debería revisarse\n4. Pruebas (si tienes)",
            COLOR_AMBAR,
        )

    @ui.button(label="Soporte General", emoji="💬", style=discord.ButtonStyle.primary, custom_id="ticket_soporte")
    async def soporte(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "soporte",
            "💬 Soporte General",
            "Cuéntanos en qué te ayudamos. Un miembro del staff te responderá pronto.",
            COLOR_AMBAR,
        )

    @ui.button(label="Reportar Bug", emoji="🐞", style=discord.ButtonStyle.secondary, custom_id="ticket_bug")
    async def bug(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "bug",
            "🐞 Reporte de Bug",
            "Escribe aquí:\n1. Error encontrado\n2. Modalidad o zona\n3. Cómo reproducirlo\n4. Capturas / video",
            COLOR_AMBAR,
        )

    @ui.button(label="Rollback", emoji="⏪", style=discord.ButtonStyle.secondary, custom_id="ticket_rollback")
    async def rollback(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "rollback",
            "⏪ Solicitud de Rollback",
            "Escribe aquí:\n1. Tu nick en Minecraft\n2. Qué perdiste (ítems / base / progreso)\n3. Cuándo y cómo ocurrió\n4. Pruebas (si tienes)",
            COLOR_AMBAR,
        )


@bot.command()
async def panel(ctx):
    descripcion = (
        "Selecciona la categoría correspondiente para abrir un canal privado con el staff:\n\n"
        "> • 🛡️ **Reportar Jugador** — Incumplimiento de normas\n"
        "> • ⚖️ **Apelación** — Revisión de ban o mute\n"
        "> • 💬 **Soporte General** — Dudas o ayuda\n"
        "> • 🐞 **Reportar Bug** — Fallos en el servidor\n"
        "> • ⏪ **Rollback** — Pérdida por lag o error"
    )
    embed = embed_base(ctx.guild, titulo="ᴛɪᴄᴋᴇᴛꜱ • ᴍɪᴅᴀꜱᴍᴄ", descripcion=descripcion)
    await ctx.send(embed=embed, view=PanelTickets())


@bot.command()
async def ip(ctx):
    embed = embed_base(
        ctx.guild,
        titulo="ᴄᴏɴᴇxɪóɴ • ᴍɪᴅᴀꜱᴍᴄ",
        description="Conéctate desde Java o Bedrock con los siguientes datos:",
    )
    embed.add_field(name="IP Java", value="`midasmc.holy.gg`", inline=False)
    embed.add_field(name="IP Bedrock", value="`ut07.holy.gg`", inline=True)
    embed.add_field(name="Puerto", value="`5524`", inline=True)
    embed.add_field(name="Owner", value="@ItzQyrvex", inline=False)
    embed.add_field(name="Rol Base", value="Miembro", inline=False)
    await ctx.send(embed=embed)


@bot.command(aliases=["MidasMC", "mc", "info"])
async def midas(ctx):
    await ctx.invoke(bot.get_command("ip"))


@bot.command()
async def serverinfo(ctx):
    guild = ctx.guild
    embed = embed_base(guild, titulo=f"ɪɴꜰᴏ • {guild.name}")
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "No disponible", inline=True)
    embed.add_field(name="Miembros", value=f"`{guild.member_count}`", inline=True)
    embed.add_field(name="Canales", value=f"`{len(guild.channels)}`", inline=True)
    embed.add_field(name="Roles", value=f"`{len(guild.roles)}`", inline=True)
    await ctx.send(embed=embed)


@bot.event
async def on_ready():
    bot.add_view(PanelTickets())
    bot.add_view(CerrarTicket())
    bot.add_view(RolMiembro())
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Game(name=ESTADO_BOT),
    )
    print(f"Conectado como {bot.user}")


@bot.event
async def on_member_join(member):
    rol = discord.utils.get(member.guild.roles, name=ROL_MIEMBRO)
    if rol:
        try:
            await member.add_roles(rol)
        except discord.Forbidden:
            pass

    canal = member.guild.get_channel(CANAL_BIENVENIDAS_ID)
    if canal is None:
        canal = discord.utils.get(member.guild.text_channels, name="bienvenidas")
    if canal is None:
        return

    reglas = formato_canal(member.guild, CANAL_REGLAS_ID, "reglas")
    tickets = formato_canal(member.guild, CANAL_TICKETS_ID, "tickets")
    general = formato_canal(member.guild, CANAL_GENERAL_ID, "general")

    emoji_ip_java = resolver_emoji(member.guild, EMOJI_IP_JAVA)
    emoji_ip_bedrock = resolver_emoji(member.guild, EMOJI_IP_BEDROCK)
    emoji_puerto = resolver_emoji(member.guild, EMOJI_PUERTO)

    lineas_conexion = [
        f"> • {emoji_ip_java} **IP Java:** `midasmc.holy.gg`",
        f"> • {emoji_ip_bedrock} **IP Bedrock:** `ut07.holy.gg`",
        f"> • {emoji_puerto} **Puerto:** `5524`",
    ]
    if TIENDA_URL:
        lineas_conexion.append(f"> • 🛒 **Tienda:** {TIENDA_URL}")

    descripcion = (
        f"¡Bienvenido {member.mention}! Esperamos que disfrutes tu estadía en **MidasMC**.\n\n"
        f"> • {reglas}\n"
        f"> • {tickets}\n"
        f"> • {general}\n\n"
        "• **Te dejamos información para entrar:**\n"
        + "\n".join(lineas_conexion)
    )

    embed = discord.Embed(description=descripcion, color=COLOR_AMBAR)
    embed.set_author(
        name="ᴍɪᴅᴀꜱᴍᴄ ɴᴇᴛᴡᴏʀᴋ",
        icon_url=member.guild.icon.url if member.guild.icon else None,
    )
    if member.display_avatar:
        embed.set_thumbnail(url=member.display_avatar.url)
    if BANNER_BIENVENIDAS_URL:
        embed.set_image(url=BANNER_BIENVENIDAS_URL)
    embed.set_footer(text=f"Miembro #{member.guild.member_count} • MidasMC")

    await canal.send(embed=embed)


@bot.command()
@commands.has_permissions(administrator=True)
async def testbienvenida(ctx, miembro: discord.Member = None):
    objetivo = miembro or ctx.author
    await on_member_join(objetivo)
    await ctx.send(f"Prueba enviada para {objetivo.mention}.", delete_after=5)


bot.run(os.getenv("TOKEN"))
