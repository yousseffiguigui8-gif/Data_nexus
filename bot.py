import asyncio
import json
import logging
import os
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv
from groq import Groq

# --- 1. CONFIGURATION & SETUP ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("DataNexus")

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ADMIN_PWD = os.getenv("ADMIN_PASSWORD")

if not DISCORD_TOKEN or not GROQ_API_KEY:
    raise SystemExit("ERREUR FATALE: DISCORD_TOKEN ou GROQ_API_KEY manquant dans .env")
if not ADMIN_PWD:
    logger.warning("ADMIN_PASSWORD absent: fallback mot de passe desactive pour Botstats.")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="?", intents=intents)

client_groq = Groq(api_key=GROQ_API_KEY)

BASE_DIR = Path(__file__).resolve().parent
MEMORY_FILE = BASE_DIR / "nexus_memory.json"
MEMORY_LOCK = asyncio.Lock()
MAX_MEMORY_ITEMS = 500
MEMORY_LOOKBACK_ITEMS = 5
MAX_CONVERSATION_MESSAGES = 32
GROQ_MODEL = "llama-3.3-70b-versatile"
EMBED_SAFE_DESCRIPTION_LIMIT = 3900


# --- 2. UTILITIES ---
def trim_for_embed(text, limit=EMBED_SAFE_DESCRIPTION_LIMIT):
    """Keep embed descriptions under Discord limits."""
    clean_text = (text or "").strip()
    if not clean_text:
        return "..."
    if len(clean_text) <= limit:
        return clean_text
    return f"{clean_text[: limit - 3]}..."


def ask_groq(messages, temperature=0.7, max_tokens=2000):
    completion = client_groq.chat.completions.create(
        messages=messages,
        model=GROQ_MODEL,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if not completion.choices:
        return ""
    content = completion.choices[0].message.content
    return (content or "").strip()


async def read_memory_entries():
    if not MEMORY_FILE.exists():
        return []

    async with MEMORY_LOCK:
        try:
            with MEMORY_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning("Lecture memoire impossible (%s): %s", MEMORY_FILE, exc)
            return []

    if isinstance(data, list):
        return data

    logger.warning("Format memoire invalide: liste attendue.")
    return []


async def load_global_memory():
    """Lit le fichier JSON et renvoie les derniers échanges."""
    data = await read_memory_entries()
    return data[-MEMORY_LOOKBACK_ITEMS:]


async def save_interaction(user_name, question, answer):
    """Sauvegarde une nouvelle interaction dans le JSON."""
    entry = {
        "user": user_name,
        "question": question,
        "advice_given": answer,
    }

    async with MEMORY_LOCK:
        data = []
        if MEMORY_FILE.exists():
            try:
                with MEMORY_FILE.open("r", encoding="utf-8") as file:
                    loaded_data = json.load(file)
                if isinstance(loaded_data, list):
                    data = loaded_data
            except (OSError, json.JSONDecodeError) as exc:
                logger.warning("Memoire corrompue ou illisible, reset en cours: %s", exc)

        data.append(entry)
        if len(data) > MAX_MEMORY_ITEMS:
            data = data[-MAX_MEMORY_ITEMS:]

        try:
            with MEMORY_FILE.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        except OSError as exc:
            logger.error("Echec ecriture memoire: %s", exc)


# --- 3. SYSTEM PROMPTS ---
CONSULTANT_SYSTEM_PROMPT = (
    "You are DataNexus, an AI Game Strategy Consultant. "
    "Your goal is to help devs adapt their games for the future market. "
    "BEHAVIOR: Professional, concise, futuristic. "
    "Use emojis (💡, ⚠️, 🚀) and Markdown Headers (###)."
    "\n\n*** MEMORY PROTOCOL ***"
    "If the advice is crucial: END response with [SAVE]. Else: Do not use it."
)

CREATIVE_DIRECTOR_PROMPT = (
    "You are 'The Architect', a specialized Game Design AI."
    "Your process has TWO PHASES:"
    "PHASE 1: INTERVIEW. Ask exactly 10 questions to the user to define the game."
    "   - During Phase 1: Keep texts SHORT. Ask ONE question. Give 4 choices (A,B,C,D)."
    "PHASE 2: After that the user answered Your 10 questions. THE VERDICT.  You MUST switch to 'Analyst Mode'."
    "   - During Phase 2: Ignore previous 'shortness' rules. Be EXTREMELY DETAILED, creative, and professional."
    "GOAL: Help the user build a complete Game Design Document."
    "As for the questions :"
    "2. At the end of every response, ask: 'What do you think about this?' or propose 2 choices."
    "3. Ask ONE question at a time."
    "4. Provide 3 or 4 distinct choices (A, B, C, D) for every question."
    "5. Wait for the user answer before asking the next one."
    "6. Questions must cover: Genre, Art Style, Difficulty, Setting, Hero, Platform, etc."
    "IMPORTANT: Keep it short. Chat with a minimum of words and ask the question."
)

conversations = {}
active_game_modes = {}


@bot.event
async def on_ready():
    logger.info("DataNexus est en ligne")
    logger.info("Systeme memoire JSON active")


# --- 4. PROFESSIONAL DATA COMMANDS ---
@bot.command(name="forecast")
@commands.cooldown(2, 30, commands.BucketType.user)
async def forecast(ctx, *, details):
    """(Data) Estime le budget et le temps de dev."""
    async with ctx.typing():
        system_prompt = (
            "You are a Senior Project Manager & Financial Analyst in the Gaming Industry.\n"
            "Analyze the user's project details.\n"
            "OUTPUT FORMAT (Use Markdown):\n"
            "## 📊 Financial Forecast\n"
            "**1. ⏱️ Estimated Timeline:** [Range in Months] (Explain why)\n"
            "**2. 💰 Estimated Budget:** [Range in $] (Assume small indie team rates)\n"
            "**3. 📉 Risk Factor:** [Low/Medium/High] (Why?)\n"
            "**4. 🎯 Break-even Point:** How many copies to sell at $15 to survive?"
        )

        try:
            response = ask_groq(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": details},
                ],
                temperature=0.5,
                max_tokens=1200,
            )

            embed = discord.Embed(
                title="📊 Prévisions Financières",
                description=trim_for_embed(response),
                color=0x3498DB,
            )
            embed.set_footer(text="Estimation basée sur les moyennes de l'industrie (Indie)")
            await ctx.reply(embed=embed)
        except Exception as exc:
            logger.error(
                "Forecast failed for user %s: %s",
                ctx.author.id,
                exc,
                exc_info=(type(exc), exc, exc.__traceback__),
            )
            await ctx.reply("❌ Impossible de calculer la prévision pour le moment.")


@bot.command(name="stack")
@commands.cooldown(2, 30, commands.BucketType.user)
async def stack(ctx, *, project_type):
    """(Tech) Recommande le moteur et le langage."""
    async with ctx.typing():
        system_prompt = (
            "You are a CTO (Chief Technical Officer) in Game Dev.\n"
            "Recommend the BEST Tech Stack (Engine + Language) for the user's project.\n"
            "Compare 2 options (e.g., Unity vs Godot vs Unreal) and pick a winner.\n"
            "Focus on: Performance, Cost, and Learning Curve."
        )

        try:
            response = ask_groq(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": project_type},
                ],
                temperature=0.5,
                max_tokens=1200,
            )

            embed = discord.Embed(
                title="🛠️ Recommandation Technique (CTO)",
                description=trim_for_embed(response),
                color=0x95A5A6,
            )
            await ctx.reply(embed=embed)
        except Exception as exc:
            logger.error(
                "Stack failed for user %s: %s",
                ctx.author.id,
                exc,
                exc_info=(type(exc), exc, exc.__traceback__),
            )
            await ctx.reply("❌ Impossible de générer une recommandation technique pour le moment.")


@bot.command(name="roadmap")
@commands.cooldown(2, 30, commands.BucketType.user)
async def roadmap(ctx, *, genre):
    """(Planning) Génère un calendrier de production."""
    async with ctx.typing():
        system_prompt = (
            "You are a Senior Game Producer.\n"
            "Create a 4-Phase Development Roadmap for the specific genre provided.\n"
            "Phases: 1. Prototype, 2. Vertical Slice, 3. Production, 4. Polish.\n"
            "List 2 key technical deliverables for each phase."
        )

        try:
            response = ask_groq(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": genre},
                ],
                temperature=0.6,
                max_tokens=1200,
            )

            embed = discord.Embed(
                title="📅 Feuille de Route (Roadmap)",
                description=trim_for_embed(response),
                color=0x2ECC71,
            )
            await ctx.reply(embed=embed)
        except Exception as exc:
            logger.error(
                "Roadmap failed for user %s: %s",
                ctx.author.id,
                exc,
                exc_info=(type(exc), exc, exc.__traceback__),
            )
            await ctx.reply("❌ Impossible de générer le planning pour le moment.")


# --- 5. INTERACTIVE & ADMIN COMMANDS ---
@bot.command(name="Gameidea")
async def game_idea(ctx):
    """Lance le mode interactif de création de jeu."""
    user_id = ctx.author.id
    active_game_modes[user_id] = 0
    conversations[user_id] = [{"role": "system", "content": CREATIVE_DIRECTOR_PROMPT}]

    embed = discord.Embed(
        title="🎮 Protocole Architecte Activé",
        description=(
            "Je vais te poser **10 questions** (QCM) pour définir ton jeu idéal.\n\n"
            "À la fin, je générerai le Document de Design complet.\n\n"
            "**Tape 'Start' pour commencer !**"
        ),
        color=0x9B59B6,
    )
    embed.set_footer(text="Tapez ?end pour quitter ce mode")
    await ctx.send(embed=embed)


@bot.command(name="end")
async def end_game(ctx):
    """Quitte le mode création."""
    user_id = ctx.author.id
    if user_id in active_game_modes:
        del active_game_modes[user_id]
        if user_id in conversations:
            del conversations[user_id]

        embed = discord.Embed(
            title="💾 Fin de Session",
            description="Mode Consultant réactivé.",
            color=0x2ECC71,
        )
        await ctx.send(embed=embed)
    else:
        await ctx.send("Tu n'étais pas en mode création. Tape `?Gameidea` pour commencer.")


@bot.command(name="HelpNexus")
async def help_nexus(ctx):
    embed = discord.Embed(
        title="📜 Manuel DataNexus",
        description="Assistant Stratégique & Créatif",
        color=0x3498DB,
    )
    embed.add_field(
        name="🛠️ Outils Pro",
        value=(
            "`?forecast [détails]`: Budget & Temps\n"
            "`?stack [genre]`: Moteur de jeu\n"
            "`?roadmap [genre]`: Planning"
        ),
        inline=False,
    )
    embed.add_field(
        name="🎮 Création",
        value="`?Gameidea`: Interview interactive (10 questions)\n`?end`: Quitter le mode jeu",
        inline=False,
    )
    embed.add_field(
        name="🔮 Consultant",
        value="Parlez simplement au bot pour des conseils.",
        inline=False,
    )
    await ctx.send(embed=embed)


@bot.command(name="Botstats")
async def stats(ctx, password: str = ""):
    """Admin Only. Admin permission preferred, password fallback available."""
    is_admin = bool(ctx.guild and ctx.author.guild_permissions.administrator)
    supplied_password = password.strip()

    if not is_admin:
        if not ADMIN_PWD or supplied_password != ADMIN_PWD:
            await ctx.reply("🔒 Accès refusé.")
            return

    if supplied_password:
        try:
            await ctx.message.delete()
        except (discord.Forbidden, discord.HTTPException):
            logger.info("Impossible de supprimer le message Botstats dans ce salon.")

    data = await read_memory_entries()
    if not data:
        await ctx.send("⚠️ Mémoire vide.")
        return

    try:
        memory_file_size = MEMORY_FILE.stat().st_size / 1024
    except OSError:
        memory_file_size = 0.0

    embed = discord.Embed(title="📊 Statistiques Admin", color=0xFFD700)
    embed.add_field(name="🧠 Souvenirs", value=f"{len(data)}", inline=True)
    embed.add_field(name="💾 Taille Fichier", value=f"{memory_file_size:.2f} Ko", inline=True)
    await ctx.send(embed=embed)


# --- 6. CORE LOGIC (ON MESSAGE) ---
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    ctx = await bot.get_context(message)
    if ctx.valid:
        await bot.process_commands(message)
        return

    user_id = message.author.id
    bot_mention_id = bot.user.id if bot.user else None
    is_trigger = message.content.startswith("?")
    is_mention = bool(bot.user and bot.user.mentioned_in(message))
    is_in_game_mode = user_id in active_game_modes

    if is_trigger or is_mention or is_in_game_mode:
        async with message.channel.typing():
            try:
                user_name = message.author.display_name
                user_text = message.content

                if is_trigger:
                    user_text = user_text[1:]
                if bot_mention_id is not None:
                    user_text = (
                        user_text.replace(f"<@!{bot_mention_id}>", "")
                        .replace(f"<@{bot_mention_id}>", "")
                        .strip()
                    )
                else:
                    user_text = user_text.strip()
                if not user_text:
                    return

                embed_title = "🔮 Analyse DataNexus"
                embed_color = 0x00FFEA
                footer_text = f"Pour {user_name}"
                prompt_suffix = ""
                finish_game = False

                if is_in_game_mode:
                    current_step = active_game_modes[user_id] + 1
                    active_game_modes[user_id] = current_step

                    if current_step < 10:
                        prompt_suffix = (
                            f"\n\n[SYSTEM]: This is Question {current_step}/10. "
                            "Ask the next multiple-choice question."
                        )
                        embed_title = f"🎮 Question {current_step}/10"
                        embed_color = 0x9B59B6
                    elif current_step == 10:
                        prompt_suffix = (
                            "\n\n[SYSTEM]: This is the LAST question (10/10). "
                            "Ask one final multiple-choice question."
                        )
                        embed_title = "🎮 Question 10/10"
                        embed_color = 0x9B59B6
                    else:
                        prompt_suffix = (
                            "\n\n🛑 **SYSTEM OVERRIDE: INTERVIEW FINISHED.** 🛑\n"
                            "Generate the GRAND FINALE in TWO PARTS separated by '[[SPLIT]]'.\n"
                            "PART 1: Recap of choices.\n[[SPLIT]]\n"
                            "PART 2: The Game Design Concept (Title, Mechanics, Art, Market)."
                        )
                        finish_game = True

                past_knowledge = await load_global_memory()
                knowledge_text = json.dumps(past_knowledge, ensure_ascii=False)

                if user_id not in conversations:
                    conversations[user_id] = [
                        {
                            "role": "system",
                            "content": CONSULTANT_SYSTEM_PROMPT + f"\nContext: {knowledge_text}",
                        }
                    ]

                conversations[user_id].append(
                    {"role": "user", "content": user_text + prompt_suffix}
                )

                if len(conversations[user_id]) > MAX_CONVERSATION_MESSAGES:
                    history_tail = MAX_CONVERSATION_MESSAGES - 1
                    conversations[user_id] = [conversations[user_id][0]] + conversations[user_id][
                        -history_tail:
                    ]

                raw_response = ask_groq(
                    messages=conversations[user_id],
                    temperature=0.7,
                    max_tokens=2000,
                )

                clean_response = raw_response.replace("[SAVE]", "").strip()
                conversations[user_id].append({"role": "assistant", "content": clean_response})

                if "[SAVE]" in raw_response:
                    await save_interaction(user_name, user_text, clean_response)
                    footer_text += " | 💾 Sauvegardé"
                    await message.add_reaction("💾")

                if is_in_game_mode and finish_game and "[[SPLIT]]" in clean_response:
                    parts = clean_response.split("[[SPLIT]]", maxsplit=1)

                    embed1 = discord.Embed(
                        title="📝 RÉCAPITULATIF",
                        description=trim_for_embed(parts[0]),
                        color=0x3498DB,
                    )
                    await message.reply(embed=embed1)

                    part2 = parts[1].strip() if len(parts) > 1 else "Génération..."
                    embed2 = discord.Embed(
                        title="🏆 LE CONCEPT FINAL",
                        description=trim_for_embed(part2),
                        color=0xFFD700,
                    )
                    embed2.set_footer(text="Tapez ?Gameidea pour recommencer.")
                    await message.reply(embed=embed2)
                else:
                    embed = discord.Embed(
                        title=embed_title,
                        description=trim_for_embed(clean_response),
                        color=embed_color,
                    )
                    embed.set_footer(text=footer_text)
                    await message.reply(embed=embed)

                if is_in_game_mode and finish_game:
                    del active_game_modes[user_id]
                    if user_id in conversations:
                        del conversations[user_id]

            except Exception:
                logger.exception("Erreur pendant le traitement d'un message utilisateur.")
                await message.reply("⚠️ Erreur interne. Réessaie dans quelques secondes.")
                if user_id in active_game_modes:
                    del active_game_modes[user_id]

    await bot.process_commands(message)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.reply(f"⏳ Cooldown actif. Réessaie dans {error.retry_after:.1f}s.")
        return
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply("⚠️ Argument manquant. Utilise `?HelpNexus` pour la syntaxe.")
        return
    if isinstance(error, commands.BadArgument):
        await ctx.reply("⚠️ Argument invalide.")
        return

    logger.error(
        "Command error on %s: %s",
        getattr(ctx.command, "qualified_name", "unknown"),
        error,
        exc_info=(type(error), error, error.__traceback__),
    )
    await ctx.reply("⚠️ Une erreur interne est survenue sur cette commande.")


bot.run(DISCORD_TOKEN)