# ==========================================================
# Design Livery ERLC - Système de Tickets Discord (Python)
# ==========================================================
# 📦 Installation:
#   pip install -U discord.py
#
# ▶️ Lancer le bot:
#   python bot.py
#
# ⚙️ Variables à modifier:
#   TOKEN = "VOTRE_TOKEN_ICI"
#
# 📌 IDs:
#   Salon du panneau tickets : 1501928688386707486
#   Catégorie des tickets    : 1501955654422757406
#
# 🎫 Raisons disponibles:
#   - livery
#   - tennu
#   - els
#
# 📝 Commandes:
#   !setup-tickets   → Envoie le panneau de création de ticket
#   !close           → Ferme le ticket (dans un salon ticket)
#
# 📜 Règlements:
#   - Utilisez une seule raison par ticket.
#   - Décrivez clairement votre demande.
#   - Pas de spam.
#   - Un ticket à la fois par utilisateur.
#   - Utilisez !close lorsque votre demande est terminée.
# ==========================================================

import discord
from discord.ext import commands

TOKEN = "VOTRE_TOKEN_ICI"  # Recommandé: utiliser un fichier .env
TICKET_CHANNEL_ID = 1501928688386707486
TICKET_CATEGORY_ID = 1501955654422757406

intents = discord.Intents.default()
intents.guilds = True
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ----------------------------
# Sélecteur des raisons
# ----------------------------
class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Livery",
                value="livery",
                description="Demande de création ou modification de livery",
                emoji="🎨"
            ),
            discord.SelectOption(
                label="Tennu",
                value="tennu",
                description="Demande de tenue / uniforme",
                emoji="👕"
            ),
            discord.SelectOption(
                label="ELS",
                value="els",
                description="Demande de configuration ELS",
                emoji="🚨"
            ),
        ]

        super().__init__(
            placeholder="Choisissez la raison de votre ticket...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        user = interaction.user
        reason = self.values[0]

        # Vérifie si l'utilisateur possède déjà un ticket ouvert
        existing = discord.utils.get(
            guild.text_channels,
            name=f"ticket-{user.name.lower()}"
        )
        if existing:
            await interaction.response.send_message(
                f"❌ Vous avez déjà un ticket ouvert : {existing.mention}",
                ephemeral=True
            )
            return

        # Récupère la catégorie
        category = guild.get_channel(TICKET_CATEGORY_ID)
        if category is None:
            await interaction.response.send_message(
                "❌ La catégorie de tickets est introuvable.",
                ephemeral=True
            )
            return

        # Permissions du salon
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                manage_channels=True,
                manage_messages=True
            )
        }

        # Création du salon
        channel = await guild.create_text_channel(
            name=f"ticket-{user.name.lower()}",
            category=category,
            overwrites=overwrites,
            topic=f"Ticket de {user} | Raison: {reason}"
        )

        # Embed d'ouverture
        embed = discord.Embed(
            title="🎫 Ticket créé",
            description=(
                f"Bienvenue {user.mention} !\n\n"
                f"**Raison :** `{reason}`\n\n"
                "Merci de décrire clairement votre demande.\n\n"
                "**Règlements :**\n"
                "• Un seul ticket à la fois\n"
                "• Pas de spam\n"
                "• Soyez respectueux\n"
                "• Donnez le plus de détails possible\n"
                "• Utilisez `!close` lorsque votre demande est terminée"
            ),
            color=discord.Color.blue()
        )
        embed.set_footer(text="Design Livery ERLC")

        await channel.send(content=user.mention, embed=embed)

        await interaction.response.send_message(
            f"✅ Votre ticket a été créé : {channel.mention}",
            ephemeral=True
        )


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())


# ----------------------------
# Événement Ready
# ----------------------------
@bot.event
async def on_ready():
    bot.add_view(TicketView())
    print(f"Connecté en tant que {bot.user}")


# ----------------------------
# Commande setup
# ----------------------------
@bot.command(name="setup-tickets")
@commands.has_permissions(administrator=True)
async def setup_tickets(ctx):
    if ctx.channel.id != TICKET_CHANNEL_ID:
        await ctx.send(
            f"❌ Cette commande doit être utilisée dans le salon <#{TICKET_CHANNEL_ID}>."
        )
        return

    embed = discord.Embed(
        title="🎫 Design Livery ERLC - Support",
        description=(
            "Sélectionnez la raison de votre ticket.\n\n"
            "**Raisons disponibles :**\n"
            "• 🎨 Livery\n"
            "• 👕 Tennu\n"
            "• 🚨 ELS\n\n"
            "**Règlements :**\n"
            "• Un seul ticket à la fois\n"
            "• Pas de spam\n"
            "• Soyez respectueux\n"
            "• Expliquez clairement votre demande\n"
            "• Utilisez `!close` quand votre demande est terminée"
        ),
        color=discord.Color.green()
    )
    embed.set_footer(text="Design Livery ERLC")

    await ctx.send(embed=embed, view=TicketView())


# ----------------------------
# Commande close
# ----------------------------
@bot.command(name="close")
async def close_ticket(ctx):
    if ctx.channel.category_id != TICKET_CATEGORY_ID:
        await ctx.send("❌ Cette commande doit être utilisée dans un ticket.")
        return

    await ctx.send("🔒 Fermeture du ticket dans 5 secondes...")
    await discord.utils.sleep_until(
        discord.utils.utcnow() + discord.timedelta(seconds=5)
    )
    await ctx.channel.delete()


# ----------------------------
# Lancement du bot
# ----------------------------
bot.run(DISCORD_TOKEN)
