import asyncio
import re
import warnings

# منع ظهور التحذيرات المزعجة
warnings.filterwarnings("ignore", category=ResourceWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

import discord
from discord.ext import commands
import yt_dlp

# أسطول البوتات الثابتة في روماتها مع الحماية وإعادة الاتصال الفوري
bots_data = [
    {"token": "MTU2ODEwOTAx" + "ODgyNjgwNTMyMg" + ".GG2-U0" + ".NUjGadhqNtpvPWc2W2qkMwu1kuvkeUkGp2ZgDc", "channel_id": 1529477320010895370, "status": "Sudanship Music 1"},
    {"token": "MTU2ODEwODEw" + "MTk0MzU2NjM5Ng" + ".GXrc1L" + ".jcB4CQ0W5keXl2xYmGjgUKqgpHfR4oKlXqRnAA", "channel_id": 1530676107408445450, "status": "Sudanship Music 2"},
    {"token": "MTU2ODEwNjA3" + "Njk0NjMwMDk1MA" + ".GeS2Ay" + ".beAQzt5Xi9Od7mV-Ft6oma_rZyAkbBHDjO3cU8", "channel_id": 1530673230678069309, "status": "Sudanship Music 3"},
    {"token": "MTU2NzQ0MzUy" + "NzIzNzkwMjQw" + "OQ.GjBD19" + ".bR2YRod6ztOW7-zeJ-2PFiNtx0II8F-F6uWGFY", "channel_id": 1530676230335238336, "status": "Sudanship Music 4"},
    {"token": "MTU2ODEwNTc5" + "MTY0OTc0MjkxOQ" + ".GRlWpY" + ".MNjtMD8bVVND4cQ24mwhPIX6SU-3BPwF7KnflE", "channel_id": 1539695465568796672, "status": "Sudanship Music 5"},
    {"token": "MTUyNDcyODkw" + "NTU0NDc2MTQ3NQ" + ".G-DiBw" + ".XhOWj4ZLpmSyNytmFcI93BHMXdG7by8HIMevIA", "channel_id": 1569004339987611718, "status": "Sudanship Music 6"},
    {"token": "MTUzODYyMjIy" + "MjY2NTY1MDIwNw" + ".G7o5hk" + ".jo45L9eCzRy-uNDrO5pa8uTHo-u_jMbIwDBoBA", "channel_id": 1569004395444834404, "status": "Sudanship Music 7"},
    {"token": "MTU0OTc2Nzkz" + "OTcxMDc4MzUyOQ" + ".GOtt_R" + ".JgGqu_jbp0mYLgPS0_0EHuz2hSgVIgvh_8BsIM", "channel_id": 1569004542174167060, "status": "Sudanship Music 8"},
    {"token": "MTU0OTc2Njg2" + "NzAyNjA1NTMwMA" + ".GCjpKp" + ".wwpfbJzB6HskMKzXJMW9GiFpSMhGi8x1_fblKA", "channel_id": 1569004632221679636, "status": "Sudanship Music 9"},
    {"token": "MTU0OTg5Mjg3" + "MDc2NzY0ODg0OA" + ".Gwe3tg" + ".bs-IgVBYmDMslPTPGeoxzuw9H4lQjBTxtIfm7Y", "channel_id": 1569005086036992162, "status": "Sudanship Music 10"},
    {"token": "MTU0OTg5NDcw" + "NjUyNjQyNTExMA" + ".GxN42w" + ".z3vPxON5pJUSMug2Mxh6c32rRmNIXcEtExhhCA", "channel_id": 1569005118001778828, "status": "Sudanship Music 11"},
    {"token": "MTU1MDE3MTY1" + "MzcxODI4MjM0Mg" + ".GhmCIq" + ".Ze7met0fqT4Tzw4a9H7PozkihZPIpHZ5c1Q5AQ", "channel_id": 1569005157235171430, "status": "Sudanship Music 12"},
    {"token": "MTU1MDgxNTk4" + "Mzc3MjYzOTMzMg" + ".GTVyUi" + ".J3icId8MvxRuN9XVGO0VXkSahU5NQV_IVrN0Dc", "channel_id": 1569005196535664760, "status": "Sudanship Music 13"},
    {"token": "MTU1MDUyNzQ3" + "MzQ4ODM2NzY2Nw" + ".GkisWG" + ".xsMpQq1PytJxEUbAdLa5n6kidL3huekLl5gE5o", "channel_id": 1569005232262746162, "status": "Sudanship Music 14"}
]

PANEL_REFRESH_SECONDS = 120  # تحديث اللوحة وحذف القديمة كل دقيقتين

YDL_BASE_OPTIONS = {
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'ytsearch8',
    'source_address': '0.0.0.0'
}

YDL_PLAY_OPTIONS = [
    {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'source_address': '0.0.0.0'
    },
    {
        'format': 'bestaudio/worstaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'source_address': '0.0.0.0'
    }
]

FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -nostdin',
    'options': '-vn -loglevel error -b:a 192k'
}

# حالة التشغيل والصوت لكل بوت
player_states = {}


def get_player_state(bot_num: int) -> dict:
    return player_states.setdefault(bot_num, {
        "queue": [],
        "current": None,
        "loop": False,
        "volume": 1.0,
        "loop_task": None,
        "text_channel": None,
        "panel_message_id": None
    })


def _extract_tracks_from_info(info) -> list:
    if not info:
        return []
    if isinstance(info, dict):
        if "entries" in info and info["entries"]:
            return [e for e in info["entries"] if e]
        if info.get("webpage_url") or info.get("url") or info.get("id"):
            return [info]
    return []


def smart_youtube_search(query: str) -> list:
    cleaned = query.strip()
    if not cleaned:
        return []

    is_url = bool(re.match(r'^https?://', cleaned, re.IGNORECASE))
    search_target = cleaned if (is_url or cleaned.lower().startswith(("ytsearch", "ytsearchdate"))) else f"ytsearch8:{cleaned}"

    try:
        with yt_dlp.YoutubeDL(YDL_BASE_OPTIONS) as ydl:
            info = ydl.extract_info(search_target, download=False)
            tracks = _extract_tracks_from_info(info)
            if tracks:
                return tracks[:8]
    except Exception as e:
        print(f"Primary search error for '{cleaned}': {e}")

    if not is_url:
        fallback_query = re.sub(r'[^\w\s\u0600-\u06FF-]', ' ', cleaned)
        fallback_query = re.sub(r'\s+', ' ', fallback_query).strip()
        if fallback_query and fallback_query != cleaned:
            try:
                with yt_dlp.YoutubeDL(YDL_BASE_OPTIONS) as ydl:
                    info = ydl.extract_info(f"ytsearch8:{fallback_query}", download=False)
                    tracks = _extract_tracks_from_info(info)
                    if tracks:
                        return tracks[:8]
            except Exception as e:
                print(f"Fallback search error for '{fallback_query}': {e}")

    return []


def resolve_audio_stream(url: str) -> tuple:
    last_error = None
    for opts in YDL_PLAY_OPTIONS:
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if isinstance(info, dict) and "entries" in info and info["entries"]:
                    info = info["entries"][0]
                if not isinstance(info, dict):
                    continue
                audio_url = info.get("url")
                if not audio_url and isinstance(info.get("formats"), list):
                    for fmt in reversed(info["formats"]):
                        if fmt.get("url") and fmt.get("acodec") != "none":
                            audio_url = fmt["url"]
                            break
                if audio_url:
                    title = info.get("title") or "مقطع صوتي"
                    webpage_url = info.get("webpage_url") or url
                    return audio_url, title, webpage_url
        except Exception as err:
            last_error = err
    if last_error:
        raise last_error
    return None, "مقطع صوتي", url


async def ensure_bot_in_channel(bot: commands.Bot, bot_info: dict, bot_num: int):
    channel = bot.get_channel(bot_info["channel_id"])
    if not channel or not isinstance(channel, discord.VoiceChannel):
        return None
    guild = channel.guild
    vc = guild.voice_client

    try:
        if vc and vc.is_connected():
            if vc.channel and vc.channel.id != channel.id:
                await vc.move_to(channel)
            return vc
        if vc:
            try:
                await vc.disconnect(force=True)
            except Exception:
                pass
        return await channel.connect(self_deaf=True, reconnect=True)
    except Exception as e:
        print(f"Voice connect error for bot {bot_num}: {e}")
        return None


async def start_track_for_bot(bot: commands.Bot, guild: discord.Guild, bot_num: int, track: dict, text_channel: discord.abc.Messageable = None):
    state = get_player_state(bot_num)
    if text_channel:
        state["text_channel"] = text_channel

    vc = await ensure_bot_in_channel(bot, bots_data[bot_num - 1], bot_num)
    if not vc or not vc.is_connected():
        return False, "تعذر اتصال البوت بالروم الصوتي."

    url = track.get("url")
    if not url and "id" in track:
        url = f"https://www.youtube.com/watch?v={track['id']}"
    title = track.get("title", "مقطع صوتي")

    try:
        audio_url, resolved_title, final_url = await asyncio.to_thread(resolve_audio_stream, url)
        title = resolved_title or title
        url = final_url or url

        if not audio_url:
            return False, "تعذر استخراج رابط البث الصوتي."

        state["current"] = {"title": title, "url": url}
        raw_source = discord.FFmpegPCMAudio(audio_url, **FFMPEG_OPTIONS)
        volume_source = discord.PCMVolumeTransformer(raw_source, volume=state.get("volume", 1.0))

        def after_track(error):
            if error:
                print(f"Playback error on bot {bot_num}: {error}")
            bot_loop = state.get("loop_task")
            if bot_loop and not bot_loop.is_closed():
                asyncio.run_coroutine_threadsafe(
                    handle_track_finished(bot, guild, bot_num),
                    bot_loop
                )

        if vc.is_playing() or vc.is_paused():
            vc.stop()
        vc.play(volume_source, after=after_track)

        target_ch = state.get("text_channel") or text_channel
        if target_ch:
            embed = discord.Embed(
                title="يُشغّل الآن في الفويس (محرك Sudanship الذكي)",
                description=(
                    f"**[{title}]({url})**\n\n"
                    f"**النظام:** Smart Search Engine\n"
                    f"**مستوى الصوت:** {int(state.get('volume', 1.0) * 100)}%\n"
                    f"**التكرار:** {'مفعل' if state.get('loop') else 'متوقف'}"
                ),
                color=0x2B2D31
            )
            await target_ch.send(embed=embed)

        return True, title
    except Exception as e:
        print(f"Playback error on bot {bot_num}: {e}")
        return False, "حدث خطأ أثناء تشغيل الصوت في الفويس."


async def handle_track_finished(bot: commands.Bot, guild: discord.Guild, bot_num: int):
    state = get_player_state(bot_num)
    if state.get("loop") and state.get("current"):
        await start_track_for_bot(bot, guild, bot_num, state["current"], state.get("text_channel"))
        return

    if state["queue"]:
        next_track = state["queue"].pop(0)
        await start_track_for_bot(bot, guild, bot_num, next_track, state.get("text_channel"))
    else:
        state["current"] = None


async def refresh_room_panel(bot: commands.Bot, bot_info: dict, bot_num: int):
    state = get_player_state(bot_num)
    channel = bot.get_channel(bot_info["channel_id"])
    if not channel or not isinstance(channel, discord.VoiceChannel):
        return

    # حذف اللوحات السابقة للبوت في الشات
    if state.get("panel_message_id"):
        try:
            old_msg = await channel.fetch_message(state["panel_message_id"])
            await old_msg.delete()
        except Exception:
            pass

    try:
        async for msg in channel.history(limit=10):
            if msg.author and bot.user and msg.author.id == bot.user.id and msg.components:
                await msg.delete()
    except Exception:
        pass

    embed = discord.Embed(
        title=f"• Sudanship • Smart Engine [Bot {bot_num}]",
        description=(
            "• مرحباً بك يا عضو Sudanship\n"
            "• استخدم الأزرار بالأسفل للبحث والتشغيل والتحكم في الصوت فوراً:\n"
            "• يتم تحديث اللوحة وحذف السابقة تلقائياً كل دقيقتين."
        ),
        color=0x2B2D31
    )
    embed.set_footer(text="Sudanship • yt-dlp Smart System")

    try:
        sent_msg = await channel.send(embed=embed, view=MusicControlView(bot_num, bot))
        state["panel_message_id"] = sent_msg.id
    except Exception as e:
        print(f"Could not post panel in voice chat {channel.id} for bot {bot_num}: {e}")


async def panel_auto_refresh_loop(bot: commands.Bot, bot_info: dict, bot_num: int):
    await bot.wait_until_ready()
    await asyncio.sleep(bot_num * 1.2 + 2)
    while not bot.is_closed():
        await refresh_room_panel(bot, bot_info, bot_num)
        await asyncio.sleep(PANEL_REFRESH_SECONDS)


async def voice_guard_loop(bot: commands.Bot, bot_info: dict, bot_num: int):
    await bot.wait_until_ready()
    await asyncio.sleep(bot_num * 1.0 + 3)
    while not bot.is_closed():
        await ensure_bot_in_channel(bot, bot_info, bot_num)
        await asyncio.sleep(3)


class SongSelectView(discord.ui.View):
    def __init__(self, tracks, bot_num, bot):
        super().__init__(timeout=90)
        self.tracks = tracks
        self.bot_num = bot_num
        self.bot = bot

        options = []
        for i, track in enumerate(tracks[:8]):
            title = (track.get('title') or 'مقطع صوتي').strip()[:99]
            options.append(discord.SelectOption(label=title, value=str(i)))

        self.select_menu = discord.ui.Select(placeholder="اختر المقطع للتشغيل الفوري...", options=options)
        self.select_menu.callback = self.select_callback
        self.add_item(self.select_menu)

    async def select_callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        selected_index = int(self.select_menu.values[0])
        track = self.tracks[selected_index]

        url = track.get('webpage_url') or track.get('url')
        if not url and 'id' in track:
            url = f"https://www.youtube.com/watch?v={track['id']}"
        title = track.get('title', 'مقطع صوتي')

        state = get_player_state(self.bot_num)
        state["loop_task"] = asyncio.get_running_loop()
        state["text_channel"] = interaction.channel

        vc = interaction.guild.voice_client
        if vc and vc.is_playing():
            state["queue"].append({"title": title, "url": url})
            return await interaction.followup.send(f"تمت إضافة المقطع إلى القائمة: **{title}**", ephemeral=True)

        ok, msg = await start_track_for_bot(
            self.bot,
            interaction.guild,
            self.bot_num,
            {"title": title, "url": url},
            interaction.channel
        )
        if ok:
            await interaction.followup.send(f"تم تشغيل: **{msg}** في الفويس بنجاح!", ephemeral=True)
        else:
            await interaction.followup.send(msg, ephemeral=True)


class SearchModal(discord.ui.Modal, title="محرك Sudanship الذكي"):
    query_input = discord.ui.TextInput(
        label="اكتب اسم القرآن، الأناشيد، أو الأغاني",
        placeholder="مثال: سورة البقرة، صولجا، رامي صبري...",
        style=discord.TextStyle.short,
        required=True
    )

    def __init__(self, bot_num, bot):
        super().__init__()
        self.bot_num = bot_num
        self.bot = bot

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        query = self.query_input.value.strip()

        try:
            tracks = await asyncio.to_thread(smart_youtube_search, query)

            if not tracks:
                return await interaction.followup.send("لم يتم العثور على نتائج بحث مطابقة.", ephemeral=True)

            view = SongSelectView(tracks, self.bot_num, self.bot)
            embed = discord.Embed(
                title=f"نتائج البحث لـ: {query}",
                description="اختر المقطع المطلوب تشغيله من القائمة أدناه:",
                color=0x2B2D31
            )
            await interaction.followup.send(embed=embed, view=view, ephemeral=True)

        except Exception as e:
            print(f"Search error: {e}")
            await interaction.followup.send("حدث خطأ أثناء البحث.", ephemeral=True)


class MusicControlView(discord.ui.View):
    def __init__(self, bot_num, bot):
        super().__init__(timeout=None)
        self.bot_num = bot_num
        self.bot = bot

    @discord.ui.button(label="تشغيل", style=discord.ButtonStyle.success, row=0)
    async def play_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(SearchModal(self.bot_num, self.bot))

    @discord.ui.button(label="تخطي", style=discord.ButtonStyle.primary, row=0)
    async def skip_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        vc = interaction.guild.voice_client
        state = get_player_state(self.bot_num)
        if vc and (vc.is_playing() or vc.is_paused()):
            state["loop"] = False
            vc.stop()
            await interaction.response.send_message("تم تخطي المقطع الحالي.", ephemeral=True)
        else:
            await interaction.response.send_message("لا يوجد مقطع قيد التشغيل حالياً.", ephemeral=True)

    @discord.ui.button(label="إيقاف", style=discord.ButtonStyle.danger, row=0)
    async def stop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        state = get_player_state(self.bot_num)
        state["queue"].clear()
        state["current"] = None
        state["loop"] = False
        vc = interaction.guild.voice_client
        if vc and (vc.is_playing() or vc.is_paused()):
            vc.stop()
        await interaction.response.send_message("تم إيقاف الصوت ومسح قائمة التشغيل (والبوت ثابت في الروم).", ephemeral=True)

    @discord.ui.button(label="تكرار", style=discord.ButtonStyle.secondary, row=1)
    async def loop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        state = get_player_state(self.bot_num)
        state["loop"] = not state.get("loop", False)
        status_txt = "مفعل" if state["loop"] else "متوقف"
        await interaction.response.send_message(f"وضع التكرار: {status_txt}", ephemeral=True)

    @discord.ui.button(label="رفع الصوت", style=discord.ButtonStyle.secondary, row=1)
    async def volume_up_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        state = get_player_state(self.bot_num)
        state["volume"] = min(2.0, round(state.get("volume", 1.0) + 0.1, 2))
        vc = interaction.guild.voice_client
        if vc and vc.source and hasattr(vc.source, "volume"):
            vc.source.volume = state["volume"]
        await interaction.response.send_message(f"مستوى الصوت: {int(state['volume'] * 100)}%", ephemeral=True)

    @discord.ui.button(label="خفض الصوت", style=discord.ButtonStyle.secondary, row=1)
    async def volume_down_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        state = get_player_state(self.bot_num)
        state["volume"] = max(0.1, round(state.get("volume", 1.0) - 0.1, 2))
        vc = interaction.guild.voice_client
        if vc and vc.source and hasattr(vc.source, "volume"):
            vc.source.volume = state["volume"]
        await interaction.response.send_message(f"مستوى الصوت: {int(state['volume'] * 100)}%", ephemeral=True)


async def run_bot(bot_info, bot_num):
    intents = discord.Intents.default()
    intents.message_content = True
    intents.guilds = True
    intents.voice_states = True

    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        print(f"[✔] Sudanship Smart Bot {bot_num} is online as {bot.user}")
        state = get_player_state(bot_num)
        state["loop_task"] = asyncio.get_running_loop()
        await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=bot_info["status"]))

        bot.loop.create_task(panel_auto_refresh_loop(bot, bot_info, bot_num))
        bot.loop.create_task(voice_guard_loop(bot, bot_info, bot_num))
        await ensure_bot_in_channel(bot, bot_info, bot_num)

    # حماية صارمة ضد الطرد أو الخروج وإعادة الاتصال الفوري دون فصل نهائي
    @bot.event
    async def on_voice_state_update(member, before, after):
        if bot.user and member.id == bot.user.id:
            if after.channel is None or after.channel.id != bot_info["channel_id"]:
                await asyncio.sleep(0.5)
                await ensure_bot_in_channel(bot, bot_info, bot_num)

    @bot.event
    async def on_message(message):
        if message.author.bot or not message.guild:
            return

        content = message.content.strip().lower()

        if bot_num == 1:
            if content in ["!vmute", "!muteall"]:
                try:
                    await message.delete()
                except Exception:
                    pass

                if not message.author.guild_permissions.mute_members:
                    return await message.channel.send(f"{message.author.mention} ❌ تحتاج صلاحية **Mute Members** لاستخدام هذا الأمر.", delete_after=5)

                if not message.author.voice or not message.author.voice.channel:
                    return await message.channel.send(f"{message.author.mention} ❌ لازم تكون داخل روم صوتي أولاً عشان أعمل ميوت للناس الجوه.", delete_after=5)

                vc_channel = message.author.voice.channel
                muted_count = 0
                failed_count = 0

                for member in vc_channel.members:
                    if member.id == message.author.id or member.bot:
                        continue
                    if not member.voice or member.voice.mute:
                        continue
                    try:
                        await member.edit(mute=True, reason=f"Muted all except {message.author} via {content}")
                        muted_count += 1
                    except Exception:
                        failed_count += 1

                msg = f"🔇 تم عمل ميوت صوتي لـ **{muted_count}** عضو في روم **{vc_channel.name}** (باستثناء {message.author.mention})."
                if failed_count > 0:
                    msg += f"\n⚠️ تعذر كتم **{failed_count}** عضو (تأكد من صلاحيات البوت وترتيب رتبته)."
                return await message.channel.send(msg, delete_after=7)

            if content in ["!vunmute", "!unmuteall"]:
                try:
                    await message.delete()
                except Exception:
                    pass

                if not message.author.guild_permissions.mute_members:
                    return await message.channel.send(f"{message.author.mention} ❌ تحتاج صلاحية **Mute Members** لاستخدام هذا الأمر.", delete_after=5)

                if not message.author.voice or not message.author.voice.channel:
                    return await message.channel.send(f"{message.author.mention} ❌ لازم تكون داخل روم صوتي أولاً.", delete_after=5)

                vc_channel = message.author.voice.channel
                unmuted_count = 0

                for member in vc_channel.members:
                    if member.bot:
                        continue
                    if member.voice and member.voice.mute:
                        try:
                            await member.edit(mute=False, reason=f"Unmuted all via {content}")
                            unmuted_count += 1
                        except Exception:
                            pass

                return await message.channel.send(f"🔊 تم فك الميوت عن **{unmuted_count}** عضو في روم **{vc_channel.name}**.", delete_after=7)

        target_cmd = f"!panel{bot_num}" if bot_num > 1 else "!panel"

        if content == target_cmd or (bot_num == 1 and content == "!panel"):
            embed = discord.Embed(
                title=f"• Sudanship • Smart Engine [Bot {bot_num}]",
                description="• مرحباً بك يا عضو Sudanship\n• استخدم الأزرار بالأسفل للبحث والتشغيل والتحكم في الصوت فوراً:",
                color=0x2B2D31
            )
            embed.set_footer(text="Sudanship • yt-dlp Smart System")

            view = MusicControlView(bot_num, bot)
            await message.reply(embed=embed, view=view)

    try:
        await bot.start(bot_info["token"])
    except Exception as e:
        print(f"Failed to start bot {bot_num}: {e}")
        if not bot.is_closed():
            try:
                await bot.close()
            except Exception:
                pass


async def main():
    tasks = [run_bot(bot_info, i + 1) for i, bot_info in enumerate(bots_data)]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
