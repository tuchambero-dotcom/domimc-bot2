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

# URL directa de imagen (PNG/JPG) para el banner inferior tipo MineOra (opcional)
BANNER_BIENVENIDAS_URL = ""
TIENDA_URL = ""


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


class RolMiembro(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Obtener rol Miembro", style=discord.ButtonStyle.green, custom_id="rol_miembro")
    async def dar_rol(self, interaction: discord.Interaction, button: ui.Button):
        rol = discord.utils.get(interaction.guild.roles, name=ROL_MIEMBRO)
        if not rol:
            await interaction.response.send_message("No encontre el rol Miembro, avisale a un admin.", ephemeral=True)
            return
        if rol in interaction.user.roles:
            await interaction.response.send_message("Ya tenes el rol Miembro.", ephemeral=True)
            return
        await interaction.user.add_roles(rol)
        await interaction.response.send_message("Listo! Ya tenes el rol Miembro en MidasMC", ephemeral=True)


@bot.command()
async def verificar(ctx):
    embed = discord.Embed(
        title="Verificacion MidasMC | ",
        description="Toca el boton para obtener el rol Miembro y acceder a todo el servidor.",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed, view=RolMiembro())


class CerrarTicket(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Cerrar Ticket", style=discord.ButtonStyle.red, custom_id="cerrar_ticket")
    async def cerrar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("Cerrando ticket...", ephemeral=True)
        await interaction.channel.delete()


async def crear_ticket(interaction, tipo, titulo, descripcion, color):
    guild = interaction.guild
    categoria = guild.get_channel(CATEGORIA_ID) if CATEGORIA_ID != 0 else None
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
    }
    canal = await guild.create_text_channel(
        name=f"{tipo}-{interaction.user.name}",
        overwrites=overwrites,
        category=categoria
    )
    embed = discord.Embed(title=titulo, description=descripcion, color=color)
    embed.add_field(name="Miembro", value=interaction.user.mention, inline=False)
    embed.add_field(name="Tipo", value=tipo, inline=False)
    await canal.send(embed=embed, view=CerrarTicket())
    await interaction.response.send_message(f"Ticket creado: {canal.mention}", ephemeral=True)


class PanelTickets(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Reportar Jugador", style=discord.ButtonStyle.red, custom_id="ticket_reportar")
    async def reportar(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(interaction, "reporte", "Reporte de Jugador", "Escribi aca:\n1. Nombre del jugador que reportas\n2. Que hizo\n3. Pruebas (fotos / video)\n4. Cuando paso", discord.Color.red())

    @ui.button(label="Apelacion", style=discord.ButtonStyle.blurple, custom_id="ticket_apelacion")
    async def apelacion(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(interaction, "apelacion", "Apelacion de Sancion", "Escribi aca:\n1. Tu nick en Minecraft\n2. Por que te sancionaron\n3. Por que crees que deberias ser desbaneado / desmuteado\n4. Pruebas si tenes", discord.Color.blurple())

    @ui.button(label="Soporte General", style=discord.ButtonStyle.green, custom_id="ticket_soporte")
    async def soporte(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(interaction, "soporte", "Soporte General", "Contanos en que te ayudamos. Un staff te va a atender pronto.", discord.Color.green())

    @ui.button(label="Reportar Bug", style=discord.ButtonStyle.gray, custom_id="ticket_bug")
    async def bug(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(interaction, "bug", "Reporte de Bug", "Escribi aca:\n1. Que bug encontraste\n2. Donde paso (modalidad / zona)\n3. Como reproducirlo\n4. Fotos / video si tenes", discord.Color.dark_grey())

    @ui.button(label="Rollback", style=discord.ButtonStyle.blurple, custom_id="ticket_rollback")
    async def rollback(self, interaction: discord.Interaction, button: ui.Button):
        await crear_ticket(interaction, "rollback", "Solicitud de Rollback", "Escribi aca:\n1. Tu nick en Minecraft\n2. Que perdiste (items / casa / progreso)\n3. Cuando y como lo perdiste (lag / bug / crasheo)\n4. Pruebas (fotos / video) si tenes", discord.Color.orange())


@bot.command()
async def panel(ctx):
    embed = discord.Embed(
        title="Tickets | MidasMC",
        description="Elegi el tipo de ticket que necesitas:\n\nReportar Jugador - Reportar a alguien que rompe las reglas\nApelacion - Apelar un ban / mute\nSoporte General - Dudas o ayuda general\nReportar Bug - Encontraste un error en el server\nRollback - Perdiste cosas por lag / bug y queres recuperarlas",
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed, view=PanelTickets())


@bot.command()
async def ip(ctx):
    embed = discord.Embed(title="MidasMC - Informacion del Servidor", description="Entra a jugar con nosotros!", color=discord.Color.gold())
    embed.add_field(name="IP Java", value="midasmc.holy.gg", inline=False)
    embed.add_field(name="IP Bedrock", value="ut07.holy.gg", inline=True)
    embed.add_field(name="Puerto Bedrock", value="5524", inline=True)
    embed.add_field(name="Owner del Server", value="@ItzQyrvex", inline=False)
    embed.add_field(name="Roles", value="Miembro - Rol para jugar y hablar", inline=False)
    await ctx.send(embed=embed)


@bot.command(aliases=["MidasMC", "mc", "info"])
async def midas(ctx):
    await ctx.invoke(bot.get_command("ip"))


@bot.command()
async def serverinfo(ctx):
    guild = ctx.guild
    embed = discord.Embed(title=f"Info de {guild.name}", color=discord.Color.blue())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "No se pudo obtener", inline=True)
    embed.add_field(name="Miembro", value=guild.member_count, inline=True)
    embed.add_field(name="Canales", value=len(guild.channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    await ctx.send(embed=embed)


@bot.event
async def on_ready():
    bot.add_view(PanelTickets())
    bot.add_view(CerrarTicket())
    bot.add_view(RolMiembro())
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

    embed = discord.Embed(
        description=descripcion,
        color=discord.Color.from_rgb(245, 158, 11)
    )
    embed.set_author(name="MidasMC Network", icon_url=member.guild.icon.url if member.guild.icon else None)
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
