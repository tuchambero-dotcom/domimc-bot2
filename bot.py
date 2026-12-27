
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

import discord
from discord.ext import commands


# ==========================================
# CONFIGURACIÓN
# ==========================================

TOKEN = os.environ.get("DISCORD_TOKEN") or os.environ.get("TOKEN")

ROL_MIEMBRO = "Miembro"

CANAL_BIENVENIDAS_ID = 1577138498257821706
CANAL_REGLAS_ID = 1577138490750144617
CANAL_TICKETS_ID = 1577138769008664728
CANAL_GENERAL_ID = 1577138719687835680

BANNER_BIENVENDAS_PATH = "file_000000002960920e82ef0137fb8f32c2.png"
BANNER_BIENVENIDAS_URL = ""

IP_JAVA = "Domimc.xyz"
IP_BEDROCK = "Play.domimc.xyz"
PUERTO_BEDROCK = "17693"

TIENDA_URL = ""
MODALIDAD_PRINCIPAL = "FullPvP"
ESTADO_BOT = "236 Personas | FullPvP"

COLOR_AMBAR = discord.Color.from_rgb(255, 170, 50)


# ==========================================
# CATEGORÍAS Y FORMULARIOS
# ==========================================

CATEGORIAS_TICKETS = {
    "soporte": {
        "nombre": "Soporte",
        "id": 1586640937789030490,
        "emoji": "🛠️",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("¿Cuál es tu duda?", "Explicá tu duda o problema"),
            ("¿Desde cuándo sucede?", "Desde cuándo te sucede")
        ]
    },
    "reportar-user": {
        "nombre": "Reportar user",
        "id": 1586640488134344854,
        "emoji": "🚨",
        "preguntas": [
            ("Tu nick", "Tu nick de Minecraft"),
            ("Nick del reportado", "Nick del usuario que reportás"),
            ("Motivo del reporte", "Explicá por qué lo reportás"),
            ("Pruebas", "Indicá dónde están las pruebas")
        ]
    },
    "tienda": {
        "nombre": "Tienda",
        "id": 1586640032545120306,
        "emoji": "🛒",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("Producto", "Qué producto compraste o querés comprar"),
            ("Consulta", "Explicá tu problema o consulta"),
            ("Comprobante", "¿Tenés comprobante de pago?")
        ]
    },
    "apelaciones": {
        "nombre": "Apelaciones",
        "id": 1586640210643386478,
        "emoji": "⚖️",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("Sanción recibida", "Qué sanción recibiste"),
            ("Motivo", "Por qué debería retirarse"),
            ("Staff", "Quién te sancionó")
        ]
    },
    "unregister": {
        "nombre": "Unregister",
        "id": 1586639874512126064,
        "emoji": "🔓",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("Motivo", "Por qué necesitás unregister"),
            ("Problema", "Explicá tu problema para ingresar")
        ]
    },
    "estafas": {
        "nombre": "Estafas",
        "id": 1586640334337605653,
        "emoji": "💰",
        "preguntas": [
            ("Tu nick", "Tu nick de Minecraft"),
            ("Usuario involucrado", "Nick del usuario involucrado"),
            ("¿Qué ocurrió?", "Explicá qué sucedió"),
            ("Pruebas", "Indicá dónde están las pruebas")
        ]
    },
    "rollback": {
        "nombre": "Rollback",
        "id": 1586638519068135497,
        "emoji": "🔄",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("¿Qué recuperar?", "Qué necesitás recuperar"),
            ("Lugar", "En qué lugar ocurrió"),
            ("Fecha", "Cuándo ocurrió aproximadamente")
        ]
    },
    "media-apply": {
        "nombre": "Media Apply",
        "id": 1586638968823222282,
        "emoji": "🎥",
        "preguntas": [
            ("Nick de Minecraft", "Tu nick de Minecraft"),
            ("Plataforma", "Qué plataforma utilizás"),
            ("Seguidores", "Cuántos seguidores tenés"),
            ("Perfil", "Enlace de tu perfil"),
            ("¿Por qué Media?", "Por qué querés ser Media")
        ]
    }
}


# ==========================================
# SERVIDOR PARA RENDER
# ==========================================

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online!")

    def log_message(self, format, *args):
        pass


def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)

    threading.Thread(
        target=server.serve_forever,
        daemon=True
    ).start()


# ==========================================
# BOT E INTENTS
# ==========================================

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.presences = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# ==========================================
# BIENVENIDA
# ==========================================

def construir_embed_bienvenida(miembro):
    embed = discord.Embed(
        title="¡Bienvenido a DomiMC!",
        description=(
            f"¡Hola {miembro.mention}!\n\n"
            "Gracias por unirte a nuestra comunidad.\n"
            f"Te esperamos en **{MODALIDAD_PRINCIPAL}**.\n\n"
            f"**Java:** `{IP_JAVA}`\n"
            f"**Bedrock:** `{IP_BEDROCK}`\n"
            f"**Puerto:** `{PUERTO_BEDROCK}`\n\n"
            f"Leé las reglas en <#{CANAL_REGLAS_ID}>.\n"
            "¡Que disfrutes tu estadía!"
        ),
        color=COLOR_AMBAR
    )

    embed.set_thumbnail(url=miembro.display_avatar.url)

    archivo = None

    if os.path.exists(BANNER_BIENVENDAS_PATH):
        archivo = discord.File(
            BANNER_BIENVENDAS_PATH,
            filename="banner.png"
        )
        embed.set_image(url="attachment://banner.png")

    elif BANNER_BIENVENIDAS_URL:
        embed.set_image(url=BANNER_BIENVENIDAS_URL)

    embed.set_footer(text="DomiMC | Comunidad")

    return embed, archivo


@bot.event
async def on_member_join(miembro):
    canal = bot.get_channel(CANAL_BIENVENIDAS_ID)

    if canal is None:
        return

    embed, archivo = construir_embed_bienvenida(miembro)

    if archivo:
        await canal.send(embed=embed, file=archivo)
    else:
        await canal.send(embed=embed)


# ==========================================
# VERIFICACIÓN
# ==========================================

class RolMiembro(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Verificar",
        emoji="✅",
        style=discord.ButtonStyle.success,
        custom_id="rol_miembro"
    )
    async def verificar(self, interaction, button):
        rol = discord.utils.get(
            interaction.guild.roles,
            name=ROL_MIEMBRO
        )

        if rol is None:
            await interaction.response.send_message(
                "No encontré el rol Miembro.",
                ephemeral=True
            )
            return

        if rol in interaction.user.roles:
            await interaction.response.send_message(
                "Ya estás verificado.",
                ephemeral=True
            )
            return

        await interaction.user.add_roles(rol)

        await interaction.response.send_message(
            "¡Te verificaste correctamente!",
            ephemeral=True
        )


# ==========================================
# CERRAR TICKET
# ==========================================

class CerrarTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Cerrar ticket",
        emoji="🔒",
        style=discord.ButtonStyle.danger,
        custom_id="cerrar_ticket"
    )
    async def cerrar(self, interaction, button):
        await interaction.response.send_message(
            "Cerrando el ticket...",
            ephemeral=True
        )

        await interaction.channel.delete(
            reason=f"Ticket cerrado por {interaction.user}"
        )


# ==========================================
# CREAR TICKET
# ==========================================

async def crear_ticket(interaction, categoria_key, respuestas):
    datos = CATEGORIAS_TICKETS[categoria_key]

    categoria = interaction.guild.get_channel(datos["id"])

    if not isinstance(categoria, discord.CategoryChannel):
        await interaction.response.send_message(
            "No encontré la categoría. Revisá el ID.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    nombre_usuario = "".join(
        c for c in interaction.user.name.lower()
        if c.isalnum() or c in "-_"
    )

    nombre_canal = f"ticket-{categoria_key}-{nombre_usuario}"

    permisos = {
        interaction.guild.default_role:
            discord.PermissionOverwrite(view_channel=False),

        interaction.user:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True,
                embed_links=True
            ),

        interaction.guild.me:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_channels=True
            )
    }

    canal = await interaction.guild.create_text_channel(
        name=nombre_canal[:100],
        category=categoria,
        overwrites=permisos,
        reason=f"Ticket de {interaction.user}"
    )

    embed = discord.Embed(
        title=f"{datos['emoji']} {datos['nombre']}",
        description=(
            f"Hola {interaction.user.mention}.\n"
            "Tu ticket fue creado correctamente.\n\n"
            "El equipo de DomiMC atenderá tu solicitud."
        ),
        color=COLOR_AMBAR
    )

    embed.add_field(
        name="Usuario",
        value=interaction.user.mention,
        inline=False
    )

    for pregunta, respuesta in respuestas:
        embed.add_field(
            name=pregunta,
            value=respuesta or "Sin respuesta",
            inline=False
        )

    embed.set_footer(text="DomiMC | Sistema de tickets")

    await canal.send(
        content=interaction.user.mention,
        embed=embed,
        view=CerrarTicket()
    )

    await interaction.followup.send(
        f"¡Tu ticket fue creado! {canal.mention}",
        ephemeral=True
    )


# ==========================================
# FORMULARIOS PERSONALIZADOS
# ==========================================

class NickTicketModal(discord.ui.Modal):
    def __init__(self, categoria_key):
        datos = CATEGORIAS_TICKETS[categoria_key]

        super().__init__(
            title=f"Ticket: {datos['nombre']}"
        )

        self.categoria_key = categoria_key
        self.campos = []

        for numero, (pregunta, placeholder) in enumerate(
            datos["preguntas"]
        ):
            campo = discord.ui.TextInput(
                label=pregunta,
                placeholder=placeholder,
                style=discord.TextStyle.paragraph,
                required=True,
                max_length=500,
                custom_id=f"{categoria_key}_campo_{numero}"
            )

            self.campos.append(campo)
            self.add_item(campo)

    async def on_submit(self, interaction):
        respuestas = [
            (campo.label, campo.value)
            for campo in self.campos
        ]

        await crear_ticket(
            interaction,
            self.categoria_key,
            respuestas
        )


# ==========================================
# MENÚ DE CATEGORÍAS
# ==========================================

class CategoriasTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

        for categoria_key, datos in CATEGORIAS_TICKETS.items():
            boton = discord.ui.Button(
                label=datos["nombre"],
                emoji=datos["emoji"],
                style=discord.ButtonStyle.secondary,
                custom_id=f"categoria_ticket_{categoria_key}"
            )

            async def callback(
                interaction,
                key=categoria_key
            ):
                await interaction.response.send_modal(
                    NickTicketModal(key)
                )

            boton.callback = callback
            self.add_item(boton)


# ==========================================
# PANEL PRINCIPAL
# ==========================================

class PanelTickets(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Selecciona una categoría",
        emoji="🎫",
        style=discord.ButtonStyle.primary,
        custom_id="ticket_abrir_categorias"
    )
    async def abrir_categorias(self, interaction, button):
        embed = discord.Embed(
            title="Sistema de tickets",
            description=(
                "Seleccioná la categoría correspondiente "
                "a tu consulta.\n\n"
                "Después completá el formulario para "
                "crear tu ticket."
            ),
            color=COLOR_AMBAR
        )

        await interaction.response.send_message(
            embed=embed,
            view=CategoriasTicket(),
            ephemeral=True
        )


# ==========================================
# EVENTOS
# ==========================================

vistas_registradas = False


@bot.event
async def on_ready():
    global vistas_registradas

    if not vistas_registradas:
        bot.add_view(RolMiembro())
        bot.add_view(CerrarTicket())
        bot.add_view(PanelTickets())
        bot.add_view(CategoriasTicket())

        vistas_registradas = True

    await bot.change_presence(
        activity=discord.Game(name=ESTADO_BOT)
    )

    print(f"Conectado como {bot.user}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    print(f"RECIBI MENSAJE: {message.content}")

    await bot.process_commands(message)


# ==========================================
# COMANDO VERIFICACIÓN
# ==========================================

@bot.command()
@commands.has_permissions(administrator=True)
async def verificar(ctx):
    embed = discord.Embed(
        title="Verificación DomiMC",
        description=(
            "Para acceder al servidor, "
            "presioná el botón de abajo."
        ),
        color=COLOR_AMBAR
    )

    await ctx.send(
        embed=embed,
        view=RolMiembro()
    )


# ==========================================
# COMANDO TICKETS
# ==========================================

@bot.command()
@commands.has_permissions(administrator=True)
async def tickets(ctx):
    embed = discord.Embed(
        title="🎫 Tickets DomiMC",
        description=(
            "¿Necesitás ayuda?\n\n"
            "Presioná **Selecciona una categoría** "
            "y elegí el tipo de ticket que necesitás.\n\n"
            "Completá el formulario para abrir tu ticket."
        ),
        color=COLOR_AMBAR
    )

    embed.set_footer(text="DomiMC | Soporte")

    await ctx.send(
        embed=embed,
        view=PanelTickets()
    )


# ==========================================
# COMANDO PROBAR BIENVENIDA
# ==========================================

@bot.command()
@commands.has_permissions(administrator=True)
async def testbienvenida(ctx, miembro: discord.Member = None):
    print("SE EJECUTÓ TESTBIENVENIDA")

    objetivo = miembro or ctx.author

    embed, archivo = construir_embed_bienvenida(objetivo)

    if archivo:
        await ctx.send(embed=embed, file=archivo)
    else:
        await ctx.send(embed=embed)


# ==========================================
# INICIAR BOT
# ==========================================

if not TOKEN:
    raise RuntimeError(
        "No se encontró TOKEN ni DISCORD_TOKEN."
    )

keep_alive()

bot.run(TOKEN)
