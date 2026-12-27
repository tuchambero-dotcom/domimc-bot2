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

@bot.event
async def on_ready():
    print("EL BOT INICIO CORRECTAMENTE")

    bot.add_view(RolMiembro())
    bot.add_view(CerrarTicket())
    bot.add_view(PanelTickets())

    await bot.change_presence(
        activity=discord.Game(name=ESTADO_BOT)
    )

    print(f"Conectado como {bot.user}")
# ── Identidad visual (Ámbar / Dorado #F59E0B) ────────────────────────────────
COLOR_AMBAR = discord.Color.from_rgb(245, 158, 11)
COLOR_PELIGRO = discord.Color.from_rgb(217, 119, 6)

CATEGORIA_ID = 0
ROL_MIEMBRO = "Miembro"
CANAL_BIENVENIDAS_ID = 1577138498257821706

# IDs de canales para menciones clicables en la bienvenida
CANAL_REGLAS_ID = 1577138490750144617
CANAL_TICKETS_ID = 1577138769008664728
CANAL_GENERAL_ID = 1577138719687835680

# Pega aquí el formato completo: "<:controlip:ID>", "<:cable1:ID>", "<:celular:ID>"
EMOJI_IP_JAVA = "<:controlip:0>"
EMOJI_IP_BEDROCK = "<:cable1:0>"
EMOJI_PUERTO = "<:celular:0>"

# Banner local en la raíz del repo (GitHub)
BANNER_BIENVENDAS_PATH = "file_000000002960920e82ef0137fb8f32c2.png"
BANNER_BIENVENIDAS_URL = ""

IP_JAVA = "Domimc.xyz"
IP_BEDROCK = "Play.domimc.xyz"
PUERTO_BEDROCK = "17693"
TIENDA_URL = ""
MODALIDAD_PRINCIPAL = "FullPvP"
ESTADO_BOT = "domimc.xyz • FullPvP"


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


def embed_base(
    guild: discord.Guild | None,
    titulo: str | None = None,
    descripcion: str | None = None,
    color: discord.Color = COLOR_AMBAR,
    footer_text: str | None = None,
) -> discord.Embed:
    embed = discord.Embed(title=titulo, description=descripcion, color=color)
    icon_url = guild.icon.url if guild and guild.icon else None
    embed.set_author(name="DOMIMC NETWORK", icon_url=icon_url)
    embed.set_footer(text=footer_text or f"DomiMC • {MODALIDAD_PRINCIPAL}")
    return embed


def construir_embed_bienvenida(member: discord.Member) -> tuple[discord.Embed, discord.File | None]:
    guild = member.guild
    canal_reglas = formato_canal(guild, CANAL_REGLAS_ID, "reglas")
    canal_tickets = formato_canal(guild, CANAL_TICKETS_ID, "tickets")
    canal_general = formato_canal(guild, CANAL_GENERAL_ID, "general")

    emoji_java = resolver_emoji(guild, EMOJI_IP_JAVA)
    emoji_bedrock = resolver_emoji(guild, EMOJI_IP_BEDROCK)
    emoji_puerto = resolver_emoji(guild, EMOJI_PUERTO)

    total_miembros = guild.member_count or len(guild.members)
    embed = embed_base(
        guild,
        titulo="BIENVENIDO A DOMIMC",
        descripcion=(
            f"¡Hola {member.mention}! Bienvenido a **DomiMC Network**.\n"
            f"Lee {canal_reglas}, charla en {canal_general} y abre un ticket en {canal_tickets} si necesitas ayuda."
        ),
        footer_text=f"Miembro #{total_miembros} • DomiMC",
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(
        name="Conexión al servidor",
        value=(
            f"{emoji_java} **Java:** `{IP_JAVA}`\n"
            f"{emoji_bedrock} **Bedrock:** `{IP_BEDROCK}`\n"
            f"{emoji_puerto} **Puerto:** `{PUERTO_BEDROCK}`"
        ),
        inline=False,
    )

    archivo = None
    if BANNER_BIENVENIDAS_PATH and os.path.exists(BANNER_BIENVENIDAS_PATH):
        nombre_archivo = os.path.basename(BANNER_BIENVENIDAS_PATH)
        archivo = discord.File(BANNER_BIENVENIDAS_PATH, filename=nombre_archivo)
        embed.set_image(url=f"attachment://{nombre_archivo}")
    elif BANNER_BIENVENIDAS_URL:
        embed.set_image(url=BANNER_BIENVENIDAS_URL)

    return embed, archivo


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
            "Listo. Ya tienes el rol **Miembro** en **DomiMC**.",
            ephemeral=True,
        )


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


async def crear_ticket(
    interaction: discord.Interaction,
    tipo: str,
    titulo: str,
    descripcion: str,
    color=COLOR_AMBAR,
):
    guild = interaction.guild
    categoria = guild.get_channel(CATEGORIA_ID) if CATEGORIA_ID != 0 else None
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
        ),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            manage_channels=True,
        ),
    }

    nombre_canal = f"ticket-{tipo}-{interaction.user.name}".lower()[:95]
    canal = await guild.create_text_channel(
        name=nombre_canal,
        category=categoria,
        overwrites=overwrites,
    )

    embed = embed_base(guild, titulo=titulo, descripcion=descripcion, color=color)
    await canal.send(content=interaction.user.mention, embed=embed, view=CerrarTicket())
    await interaction.response.send_message(f"Ticket creado en {canal.mention}.", ephemeral=True)


class PanelTickets(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Soporte", style=discord.ButtonStyle.primary, custom_id="ticket_soporte")
    async def soporte(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "soporte",
            "TICKET DE SOPORTE",
            f"Hola {interaction.user.mention}, describe tu duda o problema en **DomiMC**.",
        )

    @ui.button(label="Reporte", style=discord.ButtonStyle.danger, custom_id="ticket_reporte")
    async def reporte(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(
            interaction,
            "reporte",
            "TICKET DE REPORTE",
            f"Hola {interaction.user.mention}, adjunta pruebas o clips del incidente.",
            color=COLOR_PELIGRO,
        )


@bot.event
async def on_ready():
    bot.add_view(RolMiembro())
    bot.add_view(CerrarTicket())
    bot.add_view(PanelTickets())
    await bot.change_presence(activity=discord.Game(name=ESTADO_BOT))
    print(f"Conectado como {bot.user}")


@bot.event
async def on_member_join(member: discord.Member):
    canal = member.guild.get_channel(CANAL_BIENVENIDAS_ID)
    if not canal:
        return

    embed, archivo = construir_embed_bienvenida(member)
    if archivo:
        await canal.send(content=member.mention, embed=embed, file=archivo)
    else:
        await canal.send(content=member.mention, embed=embed)


@bot.command()
async def verificar(ctx):
    embed = embed_base(
        ctx.guild,
        titulo="VERIFICACIÓN • DOMIMC",
        description=(
            "Pulsa el botón inferior para recibir el rol **Miembro** "
            "y desbloquear el acceso completo al servidor."
        ),
    )
    await ctx.send(embed=embed, view=RolMiembro())


@bot.command()
@commands.has_permissions(administrator=True)
async def tickets(ctx):
    embed = embed_base(
        ctx.guild,
        titulo="SOPORTE • MIDASMC",
        description="Selecciona una categoría para abrir tu ticket.",
    )
    await ctx.send(embed=embed, view=PanelTickets())


@bot.command()
@commands.has_permissions(administrator=True)
async def testbienvenida(ctx, miembro: discord.Member | None = None):
    objetivo = miembro or ctx.author
    embed, archivo = construir_embed_bienvenida(objetivo)
    if archivo:
        await ctx.send(embed=embed, file=archivo)
    else:
        await ctx.send(embed=embed)


TOKEN = os.environ.get("DISCORD_TOKEN") or os.environ.get("TOKEN")
if not TOKEN:
    raise RuntimeError("Falta configurar DISCORD_TOKEN (o TOKEN) en las variables de entorno.")

bot.run(TOKEN)
