import asyncio
import warnings

# منع ظهور التحذيرات المزعجة
warnings.filterwarnings("ignore", category=ResourceWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

import discord
from discord.ext import commands
import yt_dlp

# ==========================================
# إعدادات نظام TempVoice والتحكم بالرومات
# ==========================================
TEMP_CREATOR_CHANNEL_ID = 1529243280217210990
TEMP_CATEGORY_ID = None              # ضع هنا ID الكاتيجوري (اختياري) أو اتركه None
TEMP_BOT_INDEX = 1                   # رقم البوت المسؤول عن إدارة TempVoice واللوحة

# أسطول البوتات الثابتة في روماتها مع الحماية وإعادة الاتصال الفوري
bots_data = [
    {"token": "MTU2ODEwOTAx" + "ODgyNjgwNTMyMg" + ".GG2-U0" + ".NUjGadhqNtpvPWc2W2qkMwu1kuvkeUkGp2ZgDc", "channel_id": 1529477320010895370, "status": "Music 1"},
    {"token": "MTU2ODEwODEw" + "MTk0MzU2NjM5Ng" + ".GXrc1L" + ".jcB4CQ0W5keXl2xYmGjgUKqgpHfR4oKlXqRnAA", "channel_id": 1530676107408445450, "status": "Music 2"},
    {"token": "MTU2ODEwNjA3" + "Njk0NjMwMDk1MA" + ".GeS2Ay" + ".beAQzt5Xi9Od7mV-Ft6oma_rZyAkbBHDjO3cU8", "channel_id": 1530673230678069309, "status": "Music 3"},
    {"token": "MTU2NzQ0MzUy" + "NzIzNzkwMjQw" + "OQ.GjBD19" + ".bR2YRod6ztOW7-zeJ-2PFiNtx0II8F-F6uWGFY", "channel_id": 1530676230335238336, "status": "Music 4"},
    {"token": "MTU2ODEwNTc5" + "MTY0OTc0MjkxOQ" + ".GRlWpY" + ".MNjtMD8bVVND4cQ24mwhPIX6SU-3BPwF7KnflE", "channel_id": 1539695465568796672, "status": "Music 5"},
    {"token": "MTUyNDcyODkw" + "NTU0NDc2MTQ3NQ" + ".G-DiBw" + ".XhOWj4ZLpmSyNytmFcI93BHMXdG7by8HIMevIA", "channel_id": 1569004339987611718, "status": "Music 6"},
    {"token": "MTUzODYyMjIy" + "MjY2NTY1MDIwNw" + ".G7o5hk" + ".jo45L9eCzRy-uNDrO5pa8uTHo-u_jMbIwDBoBA", "channel_id": 1569004395444834404, "status": "Music 7"},
    {"token": "MTU0OTc2Nzkz" + "OTcxMDc4MzUyOQ" + ".GOtt_R" + ".JgGqu_jbp0mYLgPS0_0EHuz2hSgVIgvh_8BsIM", "channel_id": 1569004542174167060, "status": "Music 8"},
    {"token": "MTU0OTc2Njg2" + "NzAyNjA1NTMwMA" + ".GCjpKp" + ".wwpfbJzB6HskMKzXJMW9GiFpSMhGi8x1_fblKA", "channel_id": 1569004632221679636, "status": "Music 9"},
    {"token": "MTU0OTg5Mjg3" + "MDc2NzY0ODg0OA" + ".Gwe3tg" + ".bs-IgVBYmDMslPTPGeoxzuw9H4lQjBTxtIfm7Y", "channel_id": 1569005086036992162, "status": "Music 10"},
    {"token": "MTU0OTg5NDcw" + "NjUyNjQyNTExMA" + ".GxN42w" + ".z3vPxON5pJUSMug2Mxh6c32rRmNIXcEtExhhCA", "channel_id": 1569005118001778828, "status": "Music 11"},
    {"token": "MTU1MDE3MTY1" + "MzcxODI4MjM0Mg" + ".GhmCIq" + ".Ze7met0fqT4Tzw4a9H7PozkihZPIpHZ5c1Q5AQ", "channel_id": 1569005157235171430, "status": "Music 12"},
    {"token": "MTU1MDgxNTk4" + "Mzc3MjYzOTMzMg" + ".GTVyUi" + ".J3icId8MvxRuN9XVGO0VXkSahU5NQV_IVrN0Dc", "channel_id": 1569005196535664760, "status": "Music 13"},
    {"token": "MTU1MDUyNzQ3" + "MzQ4ODM2NzY2Nw" + ".GkisWG" + ".xsMpQq1PytJxEUbAdLa5n6kidL3huekLl5gE5o", "channel_id": 1569005232262746162, "status": "Music 14"}
]

YDL_SEARCH_OPTIONS = {
    'format': 'bestaudio',
    'default_search': 'ytsearch5',
    'noplaylist': True,
    'quiet': True,
    'extract_flat': True
}

YDL_PLAY_OPTIONS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True
}

FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -nostdin',
    'options': '-vn'
}

# بيانات الرومات المؤقتة والصورة الأصلية للبوت
temp_rooms = {}
original_bot_avatar = None


def is_room_controller(member: discord.Member, room_data: dict) -> bool:
    if not room_data:
        return False
    return member.id == room_data["owner_id"] or member.id in room_data["trusted"]


async def sync_bot_name_and_room(interaction: discord.Interaction, channel: discord.VoiceChannel, new_name: str):
    clean_name = new_name.strip()[:95]
    if not clean_name:
        return False, "الاسم غير صالح."

    await channel.edit(name=clean_name)

    bot_name_status = ""
    try:
        bot_username = clean_name[:32]
        if len(bot_username) >= 2:
            await interaction.client.user.edit(username=bot_username)
            bot_name_status = " وتم تحديث اسم البوت."
    except discord.HTTPException:
        bot_name_status = " (تعذر تغيير اسم البوت حالياً بسبب حد التغيير المسموح من ديسكورد)."
    except Exception:
        pass

    return True, f"تم تغيير اسم الروم إلى: {clean_name}{bot_name_status}"


async def play_next_in_room(guild: discord.Guild, channel_id: int, text_channel: discord.abc.Messageable = None):
    room_data = temp_rooms.get(channel_id)
    if not room_data:
        return

    vc = guild.voice_client
    if not vc or not vc.is_connected():
        return

    if not room_data["queue"]:
        return

    track = room_data["queue"][0] if room_data["loop"] else room_data["queue"].pop(0)
    url = track.get("url")
    title = track.get("title", "مقطع صوتي")

    try:
        with yt_dlp.YoutubeDL(YDL_PLAY_OPTIONS) as ydl:
            info = ydl.extract_info(url, download=False)
            if "entries" in info:
                info = info["entries"][0]
            audio_url = info.get("url")

        if not audio_url:
            if text_channel:
                await text_channel.send("تعذر استخراج رابط البث الصوتي.", delete_after=6)
            return

        source = discord.FFmpegPCMAudio(audio_url, **FFMPEG_OPTIONS)
        transformer = discord.PCMVolumeTransformer(source, volume=room_data.get("volume", 1.0))

        def after_play(error):
            if error:
                print(f"Player error: {error}")
            fut = asyncio.run_coroutine_threadsafe(
                play_next_in_room(guild, channel_id, text_channel),
                guild._state.loop
            )
            try:
                fut.result(timeout=5)
            except Exception:
                pass

        if vc.is_playing():
            vc.stop()
        vc.play(transformer, after=after_play)

        if text_channel:
            embed = discord.Embed(
                title="يُشغّل الآن في الروم المؤقت",
                description=f"**[{title}]({url})**\nمستوى الصوت: {int(room_data.get('volume', 1.0) * 100)}%",
                color=0x2B2D31
            )
            await text_channel.send(embed=embed, delete_after=25)
    except Exception as e:
        print(f"Playback failed: {e}")


# ==========================================
# نوافذ الإدخال (Modals) للتحكم بالروم والصوت
# ==========================================
class RenameRoomModal(discord.ui.Modal, title="تغيير اسم الروم واسم البوت"):
    new_name = discord.ui.TextInput(label="الاسم الجديد", placeholder="اكتب الاسم الجديد للروم والبوت...", max_length=95)

    def __init__(self, channel_id: int):
        super().__init__()
        self.channel_id = channel_id

    async def on_submit(self, interaction: discord.Interaction):
        channel = interaction.guild.get_channel(self.channel_id)
        if not channel:
            return await interaction.response.send_message("الروم غير موجود.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        _, msg = await sync_bot_name_and_room(interaction, channel, self.new_name.value)
        await interaction.followup.send(msg, ephemeral=True)


class UserLimitModal(discord.ui.Modal, title="تحديد عدد الأعضاء"):
    limit_input = discord.ui.TextInput(label="الحد الأقصى للأعضاء (0 لغير محدود)", placeholder="مثال: 5 أو 0", max_length=2)

    def __init__(self, channel_id: int):
        super().__init__()
        self.channel_id = channel_id

    async def on_submit(self, interaction: discord.Interaction):
        channel = interaction.guild.get_channel(self.channel_id)
        if not channel:
            return await interaction.response.send_message("الروم غير موجود.", ephemeral=True)
        try:
            limit = int(self.limit_input.value.strip())
            if limit < 0 or limit > 99:
                raise ValueError
        except ValueError:
            return await interaction.response.send_message("أدخل رقماً صحيحاً بين 0 و 99.", ephemeral=True)

        await channel.edit(user_limit=limit)
        await interaction.response.send_message(f"تم تحديد حد الأعضاء إلى: {limit}", ephemeral=True)


class TempSongSelectView(discord.ui.View):
    def __init__(self, tracks, channel_id: int):
        super().__init__(timeout=60)
        self.tracks = tracks
        self.channel_id = channel_id

        options = []
        for i, track in enumerate(tracks[:5]):
            title = track.get("title", "مقطع صوتي")[:99]
            options.append(discord.SelectOption(label=title, value=str(i)))

        self.select_menu = discord.ui.Select(placeholder="اختر المقطع للتشغيل...", options=options)
        self.select_menu.callback = self.on_select
        self.add_item(self.select_menu)

    async def on_select(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        idx = int(self.select_menu.values[0])
        track = self.tracks[idx]
        url = track.get("url") or (f"https://www.youtube.com/watch?v={track['id']}" if "id" in track else None)
        title = track.get("title", "مقطع صوتي")

        voice_channel = interaction.guild.get_channel(self.channel_id)
        if not voice_channel or not isinstance(voice_channel, discord.VoiceChannel):
            return await interaction.followup.send("الروم الصوتي غير متاح.", ephemeral=True)

        room_data = temp_rooms.setdefault(self.channel_id, {
            "owner_id": interaction.user.id,
            "trusted": set(),
            "queue": [],
            "loop": False,
            "autoplay": False,
            "volume": 1.0
        })
        room_data["queue"].append({"title": title, "url": url})

        vc = interaction.guild.voice_client
        if not vc or not vc.is_connected():
            vc = await voice_channel.connect(self_deaf=True, reconnect=True)
        elif vc.channel.id != self.channel_id:
            await vc.move_to(voice_channel)

        if not vc.is_playing():
            await play_next_in_room(interaction.guild, self.channel_id, interaction.channel)
            await interaction.followup.send(f"بدأ تشغيل: {title}", ephemeral=True)
        else:
            await interaction.followup.send(f"تمت إضافة المقطع إلى القائمة: {title}", ephemeral=True)


class TempSearchModal(discord.ui.Modal, title="تشغيل وبحث المقاطع الصوتية"):
    query_input = discord.ui.TextInput(
        label="أدخل اسم الأغنية أو القرآن أو الرابط",
        placeholder="مثال: سورة البقرة، أو رابط من YouTube",
        style=discord.TextStyle.paragraph,
        required=True
    )

    def __init__(self, channel_id: int):
        super().__init__()
        self.channel_id = channel_id

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        query = self.query_input.value.strip()

        try:
            with yt_dlp.YoutubeDL(YDL_SEARCH_OPTIONS) as ydl:
                info = ydl.extract_info(query, download=False)
                tracks = info.get("entries", []) if isinstance(info, dict) else []

            if not tracks and isinstance(info, dict) and info.get("webpage_url"):
                tracks = [info]

            if not tracks:
                return await interaction.followup.send("لم يتم العثور على نتائج.", ephemeral=True)

            view = TempSongSelectView(tracks, self.channel_id)
            embed = discord.Embed(
                title=f"نتائج البحث لـ: {query}",
                description="اختر المقطع المطلوب من القائمة أدناه:",
                color=0x2B2D31
            )
            await interaction.followup.send(embed=embed, view=view, ephemeral=True)
        except Exception as e:
            print(f"Search error: {e}")
            await interaction.followup.send("حدث خطأ أثناء البحث.", ephemeral=True)


# ==========================================
# قائمة التحكم الكاملة بالروم المؤقت (Select Menu)
# ==========================================
class RoomManagementSelect(discord.ui.Select):
    def __init__(self, channel_id: int):
        self.channel_id = channel_id
        options = [
            discord.SelectOption(label="تغيير اسم الروم", description="تعديل اسم القناة واسم البوت", value="rename"),
            discord.SelectOption(label="تحديد عدد الأعضاء", description="وضع حد أقصى للمتواجدين بالروم", value="limit"),
            discord.SelectOption(label="قفل / فتح الروم", description="قفل أو فتح إمكانية الدخول للجميع", value="lock"),
            discord.SelectOption(label="مرئي / مخفي", description="إخفاء أو إظهار الروم للجميع", value="hide"),
            discord.SelectOption(label="فتح / قفل الشات", description="السماح أو منع الكتابة بشات الروم", value="chat"),
            discord.SelectOption(label="حظر عضو", description="منع عضو من رؤية ودخول الروم", value="block"),
            discord.SelectOption(label="إلغاء حظر عضو", description="إزالة الحظر عن عضو", value="unblock"),
            discord.SelectOption(label="طرد عضو", description="طرد عضو متواجد حالياً بالروم", value="kick"),
            discord.SelectOption(label="إضافة ثقة", description="إعطاء صلاحية لعضو للتحكم بالروم", value="trust"),
            discord.SelectOption(label="إزالة ثقة", description="سحب صلاحية التحكم من عضو", value="untrust"),
            discord.SelectOption(label="حذف الروم", description="حذف الروم المؤقت فوراً", value="delete")
        ]
        super().__init__(placeholder="لوحة التحكم في الروم المؤقت...", options=options, row=4)

    async def callback(self, interaction: discord.Interaction):
        room_data = temp_rooms.get(self.channel_id)
        channel = interaction.guild.get_channel(self.channel_id)
        if not channel or not room_data:
            return await interaction.response.send_message("هذا الروم المؤقت غير نشط.", ephemeral=True)

        if not is_room_controller(interaction.user, room_data):
            return await interaction.response.send_message("هذا الخيار لصاحب الروم أو الموثوقين فقط.", ephemeral=True)

        choice = self.values[0]

        if choice == "rename":
            await interaction.response.send_modal(RenameRoomModal(self.channel_id))
        elif choice == "limit":
            await interaction.response.send_modal(UserLimitModal(self.channel_id))
        elif choice == "lock":
            overwrites = channel.overwrites_for(interaction.guild.default_role)
            if overwrites.connect is False:
                overwrites.connect = None
                msg = "تم فتح الروم للجميع."
            else:
                overwrites.connect = False
                msg = "تم قفل الروم."
            await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
            await interaction.response.send_message(msg, ephemeral=True)
        elif choice == "hide":
            overwrites = channel.overwrites_for(interaction.guild.default_role)
            if overwrites.view_channel is False:
                overwrites.view_channel = None
                msg = "أصبح الروم مرئياً للجميع."
            else:
                overwrites.view_channel = False
                msg = "تم إخفاء الروم."
            await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
            await interaction.response.send_message(msg, ephemeral=True)
        elif choice == "chat":
            overwrites = channel.overwrites_for(interaction.guild.default_role)
            if overwrites.send_messages is False:
                overwrites.send_messages = None
                msg = "تم فتح الشات في الروم."
            else:
                overwrites.send_messages = False
                msg = "تم قفل الشات في الروم."
            await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
            await interaction.response.send_message(msg, ephemeral=True)
        elif choice == "delete":
            await interaction.response.send_message("جاري حذف الروم المؤقت...", ephemeral=True)
            temp_rooms.pop(self.channel_id, None)
            await channel.delete(reason="Deleted from TempVoice control panel")
        elif choice in ["block", "unblock", "kick", "trust", "untrust"]:
            members = [m for m in channel.members if not m.bot and m.id != room_data["owner_id"]]
            if choice in ["unblock", "untrust"]:
                members = [m for m in interaction.guild.members if not m.bot and m.id != room_data["owner_id"]]

            if not members:
                return await interaction.response.send_message("لا يوجد أعضاء متاحون لهذا الإجراء.", ephemeral=True)

            select_options = [discord.SelectOption(label=m.display_name[:99], value=str(m.id)) for m in members[:25]]
            member_select = discord.ui.Select(placeholder="اختر العضو...", options=select_options)

            async def handle_member_action(member_inter: discord.Interaction):
                target_id = int(member_select.values[0])
                target = interaction.guild.get_member(target_id)
                if not target:
                    return await member_inter.response.send_message("العضو غير موجود.", ephemeral=True)

                if choice == "block":
                    await channel.set_permissions(target, connect=False, view_channel=False)
                    if target.voice and target.voice.channel and target.voice.channel.id == self.channel_id:
                        await target.move_to(None)
                    await member_inter.response.send_message(f"تم حظر {target.mention} من الروم.", ephemeral=True)
                elif choice == "unblock":
                    await channel.set_permissions(target, overwrite=None)
                    await member_inter.response.send_message(f"تم إلغاء الحظر عن {target.mention}.", ephemeral=True)
                elif choice == "kick":
                    if target.voice and target.voice.channel and target.voice.channel.id == self.channel_id:
                        await target.move_to(None)
                        await member_inter.response.send_message(f"تم طرد {target.mention} من الروم.", ephemeral=True)
                    else:
                        await member_inter.response.send_message("العضو ليس داخل الروم حالياً.", ephemeral=True)
                elif choice == "trust":
                    room_data["trusted"].add(target.id)
                    await channel.set_permissions(target, connect=True, view_channel=True, move_members=True)
                    await member_inter.response.send_message(f"تمت إضافة {target.mention} كموثوق بالروم.", ephemeral=True)
                elif choice == "untrust":
                    room_data["trusted"].discard(target.id)
                    await channel.set_permissions(target, overwrite=None)
                    await member_inter.response.send_message(f"تمت إزالة الثقة عن {target.mention}.", ephemeral=True)

            member_select.callback = handle_member_action
            temp_view = discord.ui.View(timeout=45)
            temp_view.add_item(member_select)
            await interaction.response.send_message("اختر العضو المطلوب:", view=temp_view, ephemeral=True)


# ==========================================
# لوحة الأزرار النصية المرتبة (بدون إيموجيات على الأزرار)
# ==========================================
class TempRoomControlView(discord.ui.View):
    def __init__(self, channel_id: int):
        super().__init__(timeout=None)
        self.channel_id = channel_id
        self.add_item(RoomManagementSelect(channel_id))

    @discord.ui.button(label="تشغيل", style=discord.ButtonStyle.success, row=0)
    async def play_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(TempSearchModal(self.channel_id))

    @discord.ui.button(label="تخطي", style=discord.ButtonStyle.primary, row=0)
    async def skip_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        vc = interaction.guild.voice_client
        if vc and (vc.is_playing() or vc.is_paused()):
            vc.stop()
            await interaction.response.send_message("تم تخطي المقطع.", ephemeral=True)
        else:
            await interaction.response.send_message("لا يوجد مقطع قيد التشغيل.", ephemeral=True)

    @discord.ui.button(label="إيقاف", style=discord.ButtonStyle.danger, row=0)
    async def stop_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        room_data = temp_rooms.get(self.channel_id)
        if room_data:
            room_data["queue"].clear()
        vc = interaction.guild.voice_client
        if vc and vc.is_connected():
            await vc.disconnect()
        await interaction.response.send_message("تم إيقاف التشغيل وفصل الصوت.", ephemeral=True)

    @discord.ui.button(label="تكرار", style=discord.ButtonStyle.secondary, row=1)
    async def loop_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        room_data = temp_rooms.setdefault(self.channel_id, {
            "owner_id": interaction.user.id, "trusted": set(), "queue": [],
            "loop": False, "autoplay": False, "volume": 1.0
        })
        room_data["loop"] = not room_data["loop"]
        state = "مفعل" if room_data["loop"] else "متوقف"
        await interaction.response.send_message(f"وضع التكرار: {state}", ephemeral=True)

    @discord.ui.button(label="رفع الصوت", style=discord.ButtonStyle.secondary, row=1)
    async def vol_up_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        room_data = temp_rooms.setdefault(self.channel_id, {
            "owner_id": interaction.user.id, "trusted": set(), "queue": [],
            "loop": False, "autoplay": False, "volume": 1.0
        })
        room_data["volume"] = min(2.0, round(room_data["volume"] + 0.1, 2))
        vc = interaction.guild.voice_client
        if vc and vc.source and hasattr(vc.source, "volume"):
            vc.source.volume = room_data["volume"]
        await interaction.response.send_message(f"مستوى الصوت: {int(room_data['volume'] * 100)}%", ephemeral=True)

    @discord.ui.button(label="خفض الصوت", style=discord.ButtonStyle.secondary, row=1)
    async def vol_down_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        room_data = temp_rooms.setdefault(self.channel_id, {
            "owner_id": interaction.user.id, "trusted": set(), "queue": [],
            "loop": False, "autoplay": False, "volume": 1.0
        })
        room_data["volume"] = max(0.1, round(room_data["volume"] - 0.1, 2))
        vc = interaction.guild.voice_client
        if vc and vc.source and hasattr(vc.source, "volume"):
            vc.source.volume = room_data["volume"]
        await interaction.response.send_message(f"مستوى الصوت: {int(room_data['volume'] * 100)}%", ephemeral=True)

    @discord.ui.button(label="تلقائي", style=discord.ButtonStyle.secondary, row=2)
    async def autoplay_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        room_data = temp_rooms.setdefault(self.channel_id, {
            "owner_id": interaction.user.id, "trusted": set(), "queue": [],
            "loop": False, "autoplay": False, "volume": 1.0
        })
        room_data["autoplay"] = not room_data["autoplay"]
        state = "مفعل" if room_data["autoplay"] else "متوقف"
        await interaction.response.send_message(f"التشغيل التلقائي: {state}", ephemeral=True)

    @discord.ui.button(label="صورتك على البوت", style=discord.ButtonStyle.primary, row=2)
    async def set_user_avatar_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.avatar:
            return await interaction.response.send_message("حسابك لا يملك صورة شخصية حالياً.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        try:
            avatar_bytes = await interaction.user.avatar.read()
            await interaction.client.user.edit(avatar=avatar_bytes)
            await interaction.followup.send("تم تحديث صورة البوت إلى صورتك الشخصية.", ephemeral=True)
        except discord.HTTPException:
            await interaction.followup.send("تعذر تغيير صورة البوت حالياً بسبب حد التغيير المسموح من ديسكورد.", ephemeral=True)

    @discord.ui.button(label="الصورة الأصلية", style=discord.ButtonStyle.secondary, row=2)
    async def reset_avatar_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not original_bot_avatar:
            return await interaction.response.send_message("الصورة الأصلية غير متوفرة.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        try:
            await interaction.client.user.edit(avatar=original_bot_avatar)
            await interaction.followup.send("تمت استعادة الصورة الأصلية للبوت.", ephemeral=True)
        except discord.HTTPException:
            await interaction.followup.send("تعذر استعادة الصورة حالياً بسبب حد التغيير المسموح من ديسكورد.", ephemeral=True)


# ==========================================
# الحفاظ على اتصال البوتات الثابتة في روماتها
# ==========================================
async def rejoin_target_channel(bot, bot_info):
    channel = bot.get_channel(bot_info["channel_id"])
    if not channel or not isinstance(channel, discord.VoiceChannel):
        return
    vc = channel.guild.voice_client
    try:
        if vc and vc.is_connected():
            if vc.channel != channel:
                await vc.move_to(channel)
        else:
            if vc:
                await vc.disconnect(force=True)
            await channel.connect(self_deaf=True, reconnect=True)
    except Exception:
        pass


async def ensure_voice_connected(bot, bot_info, bot_num):
    await bot.wait_until_ready()
    await asyncio.sleep(bot_num * 1.5)
    while not bot.is_closed():
        await rejoin_target_channel(bot, bot_info)
        await asyncio.sleep(10)


async def run_bot(bot_info, bot_num):
    global original_bot_avatar
    intents = discord.Intents.default()
    intents.message_content = True
    intents.guilds = True
    intents.voice_states = True

    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        global original_bot_avatar
        print(f"[✔] Bot {bot_num} online as {bot.user}")
        if bot_num == TEMP_BOT_INDEX and bot.user and bot.user.avatar and original_bot_avatar is None:
            try:
                original_bot_avatar = await bot.user.avatar.read()
            except Exception:
                pass
        await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=bot_info["status"]))
        bot.loop.create_task(ensure_voice_connected(bot, bot_info, bot_num))

    @bot.event
    async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        if bot.user and member.id == bot.user.id:
            active_temp_ids = set(temp_rooms.keys())
            if after.channel is None or (after.channel.id != bot_info["channel_id"] and after.channel.id not in active_temp_ids):
                await rejoin_target_channel(bot, bot_info)

        if bot_num == TEMP_BOT_INDEX and TEMP_CREATOR_CHANNEL_ID and not member.bot:
            guild = member.guild

            if after.channel and after.channel.id == TEMP_CREATOR_CHANNEL_ID:
                category = guild.get_channel(TEMP_CATEGORY_ID) if TEMP_CATEGORY_ID else after.channel.category
                room_name = f"| {member.display_name}"[:95]
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(view_channel=True, connect=True),
                    member: discord.PermissionOverwrite(view_channel=True, connect=True, move_members=True, manage_channels=True)
                }
                temp_channel = await guild.create_voice_channel(
                    name=room_name,
                    category=category,
                    overwrites=overwrites,
                    reason=f"Temporary voice created for {member}"
                )
                temp_rooms[temp_channel.id] = {
                    "owner_id": member.id,
                    "trusted": set(),
                    "queue": [],
                    "loop": False,
                    "autoplay": False,
                    "volume": 1.0
                }
                try:
                    await member.move_to(temp_channel)
                except Exception:
                    pass

                embed = discord.Embed(
                    title="لوحة التحكم بالروم المؤقت والصوت",
                    description=(
                        f"صاحب الروم: {member.mention}\n"
                        "استخدم الأزرار والقائمة بالأسفل لإدارة الروم وتشغيل الصوت والقرآن والأغاني."
                    ),
                    color=0x2B2D31
                )
                await temp_channel.send(content=member.mention, embed=embed, view=TempRoomControlView(temp_channel.id))

            if before.channel and before.channel.id in temp_rooms:
                human_members = [m for m in before.channel.members if not m.bot]
                if len(human_members) == 0:
                    room_id = before.channel.id
                    temp_rooms.pop(room_id, None)
                    vc = guild.voice_client
                    if vc and vc.channel and vc.channel.id == room_id:
                        try:
                            await vc.disconnect(force=True)
                        except Exception:
                            pass
                    try:
                        await before.channel.delete(reason="Temporary voice channel is empty")
                    except Exception:
                        pass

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
                    return await message.channel.send(f"{message.author.mention} تحتاج صلاحية Mute Members لاستخدام هذا الأمر.", delete_after=5)

                if not message.author.voice or not message.author.voice.channel:
                    return await message.channel.send(f"{message.author.mention} يجب أن تكون داخل روم صوتي أولاً.", delete_after=5)

                vc_channel = message.author.voice.channel
                muted_count = 0
                failed_count = 0

                for m in vc_channel.members:
                    if m.id == message.author.id or m.bot:
                        continue
                    if not m.voice or m.voice.mute:
                        continue
                    try:
                        await m.edit(mute=True, reason=f"Muted all except {message.author} via {content}")
                        muted_count += 1
                    except Exception:
                        failed_count += 1

                msg = f"تم كتم {muted_count} عضو في روم {vc_channel.name} باستثناء {message.author.mention}."
                if failed_count > 0:
                    msg += f"\nتعذر كتم {failed_count} عضو بسبب الصلاحيات أو ترتيب الرتب."
                return await message.channel.send(msg, delete_after=7)

            if content in ["!vunmute", "!unmuteall"]:
                try:
                    await message.delete()
                except Exception:
                    pass

                if not message.author.guild_permissions.mute_members:
                    return await message.channel.send(f"{message.author.mention} تحتاج صلاحية Mute Members لاستخدام هذا الأمر.", delete_after=5)

                if not message.author.voice or not message.author.voice.channel:
                    return await message.channel.send(f"{message.author.mention} يجب أن تكون داخل روم صوتي أولاً.", delete_after=5)

                vc_channel = message.author.voice.channel
                unmuted_count = 0

                for m in vc_channel.members:
                    if m.bot:
                        continue
                    if m.voice and m.voice.mute:
                        try:
                            await m.edit(mute=False, reason=f"Unmuted all via {content}")
                            unmuted_count += 1
                        except Exception:
                            pass

                return await message.channel.send(f"تم فك الكتم عن {unmuted_count} عضو في روم {vc_channel.name}.", delete_after=7)

        if bot_num == TEMP_BOT_INDEX and content == "!temp":
            if message.author.voice and message.author.voice.channel and message.author.voice.channel.id in temp_rooms:
                ch_id = message.author.voice.channel.id
                embed = discord.Embed(
                    title="لوحة التحكم بالروم المؤقت والصوت",
                    description="استخدم الأزرار والقائمة بالأسفل لإدارة الروم وتشغيل الصوت والقرآن والأغاني.",
                    color=0x2B2D31
                )
                await message.reply(embed=embed, view=TempRoomControlView(ch_id), mention_author=False)
            else:
                await message.reply("يجب أن تكون داخل روم صوتي مؤقت لاستخدام هذه اللوحة.", mention_author=False, delete_after=5)

    try:
        await bot.start(bot_info["token"])
    except Exception as e:
        print(f"Failed to start bot {bot_num}: {e}")


async def main():
    tasks = [run_bot(bot_info, i + 1) for i, bot_info in enumerate(bots_data)]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
