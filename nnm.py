import asyncio
import os
import random
import json
from baleio import Bot, Dispatcher, types
from baleio.filters import Command
from baleio.client.session.aiohttp import AiohttpSession
from baleio.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================== تنظیمات ==================
BOT_TOKEN = os.getenv("2022525320:RrwmXWxrVTHmN6JmnhOb8Qhnnc6r13WW9LI", "2022525320:RrwmXWxrVTHmN6JmnhOb8Qhnnc6r13WW9LI")
ADMIN_IDS = [123456789]

bot = Bot(token=BOT_TOKEN, session=AiohttpSession())
dp = Dispatcher()

# ================== دیکشنری‌های بازی ==================
doz_games = {}
rps_games = {}
guess_games = {}
dice_games = {}
quiz_games = {}
word_games = {}
lottery_games = {}
slot_games = {}
coin_games = {}
wheel_games = {}
duel_games = {}
target_games = {}
blackjack_games = {}
riddle_games = {}
poll_games = {}
bet_dice_games = {}
group_guess_games = {}
color_games = {}
wordbuild_games = {}
speed_games = {}
emoji_games = {}

# ================== ذخیره امتیازات ==================
LEADERBOARD_FILE = "leaderboard.json"

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {int(k): int(v) for k, v in data.items()}
        except Exception as e:
            print(f"خطا در خوندن leaderboard: {e}")
            return {}
    return {}

def save_leaderboard():
    try:
        with open(LEADERBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump({str(k): v for k, v in leaderboard.items()}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"خطا در ذخیره leaderboard: {e}")

leaderboard = load_leaderboard()

def add_score(user_id, points=1):
    leaderboard[user_id] = leaderboard.get(user_id, 0) + points
    save_leaderboard()

# ================== ابزارها ==================
def get_name(user):
    return user.first_name or user.username or "کاربر"

def safe_int(s, default=None):
    try:
        return int(s)
    except:
        return default

async def delete_command_message(message: types.Message):
    if message.chat.type == "private":
        return
    try:
        await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    except Exception as e:
        print(f"[DELETE] {e}")

# ================== منو ==================
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "🎮 **به ربات بازی‌ها خوش آمدید!**\n\n"
        "📋 **لیست ۲۱ بازی:**\n\n"
        "**تک‌نفره:**\n"
        "`/guess` حدس عدد | `/word` حدس کلمه | `/coin` شیر یا خط\n\n"
        "**دو نفره:**\n"
        "`/doz` دوز | `/rps` سنگ کاغذ قیچی | `/duel` دوئل | `/speed` مسابقه سرعت\n\n"
        "**چند نفره:**\n"
        "`/dice` تاس | `/quiz` کوییز | `/lottery` قرعه‌کشی\n"
        "`/slot` اسلات | `/wheel` گردونه | `/target` هدف‌گیری\n"
        "`/blackjack` بلک‌جک | `/riddle` معما | `/poll` نظرسنجی\n"
        "`/betdice` تاس شرطی | `/groupguess` حدس گروهی | `/color` حدس رنگ\n"
        "`/wordbuild` کلمه‌سازی | `/emoji` حدس ایموجی\n\n"
        "🏆 `/leaderboard` جدول امتیازات\n"
        "ℹ️ `/help` راهنمای کامل"
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "📖 **راهنما:**\n\n"
        "🎮 `/doz` دوز | `/cancel_doz` لغو\n"
        "✊ `/rps` سنگ کاغذ قیچی | `/cancel_rps`\n"
        "🔢 `/guess` حدس عدد\n"
        "🎲 `/dice` تاس | `/roll` شروع | `/cancel_dice`\n"
        "🧠 `/quiz` کوییز\n"
        "📝 `/word` حدس کلمه\n"
        "🎁 `/lottery` قرعه‌کشی | `/draw` | `/cancel_lottery`\n"
        "🎰 `/slot` اسلات | `/cancel_slot`\n"
        "🪙 `/coin` شیر یا خط | `/cancel_coin`\n"
        "🎡 `/wheel` گردونه | `/cancel_wheel`\n"
        "⚔️ `/duel` دوئل | `/cancel_duel`\n"
        "🎯 `/target` هدف‌گیری | `/shoot` | `/cancel_target`\n"
        "🃏 `/blackjack` بلک‌جک | `/deal` | `/cancel_blackjack`\n"
        "🧩 `/riddle` معما | `/cancel_riddle`\n"
        "📊 `/poll` نظرسنجی | `/result` | `/cancel_poll`\n"
        "🎲 `/betdice` تاس شرطی | `/betroll` | `/cancel_betdice`\n"
        "🔢 `/groupguess` حدس گروهی | `/groupresult` | `/cancel_groupguess`\n"
        "🎨 `/color` حدس رنگ | `/colorresult` | `/cancel_color`\n"
        "📝 `/wordbuild` کلمه‌سازی | `/wordresult` | `/cancel_wordbuild`\n"
        "🏁 `/speed` مسابقه | `/go` | `/cancel_speed`\n"
        "🎭 `/emoji` حدس ایموجی | `/cancel_emoji`\n"
        "🏆 `/leaderboard` | `/resetleaderboard` (ادمین)"
    )

# ================== ۱. دوز ==================
WIN_COMBOS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def get_doz_keyboard(board_str, chat_id):
    keyboard = []
    for i in range(0, 9, 3):
        row = []
        for j in range(3):
            idx = i + j
            cell = board_str[idx]
            text = "⬜" if cell == "-" else ("❌" if cell == "X" else "⭕")
            cb = f"doz_{chat_id}_{board_str}_{idx}" if cell == "-" else "doz_ignore"
            row.append(InlineKeyboardButton(text=text, callback_data=cb))
        keyboard.append(row)
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def check_doz_winner(board):
    for a, b, c in WIN_COMBOS:
        if board[a] != "-" and board[a] == board[b] == board[c]:
            return board[a]
    if "-" not in board:
        return "Draw"
    return None

@dp.message(Command("doz"))
async def start_doz(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in doz_games and doz_games[chat_id]["status"] == "playing":
        return await message.answer("⚠️ یه بازی دوز در حال اجراست!")
    doz_games[chat_id] = {"status": "waiting", "board": "---------", "turn": "X", "player_x": None, "player_o": None}
    await message.answer(
        "🎮 **دوز دو نفره!**\n\nنفر اول ❌ | نفر دوم ⭕\n🛑 لغو: `/cancel_doz`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم!", callback_data=f"doz_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_doz"))
async def cancel_doz(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in doz_games:
        return await message.answer("❌ بازی دوزی در جریان نیست.")
    del doz_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("doz_join_"))
async def join_doz(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in doz_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = doz_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("ثبت‌نام بسته شده!", show_alert=True)
    if game["player_x"] == user_id or game["player_o"] == user_id:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    if game["player_x"] is None:
        game["player_x"] = user_id
        await callback.answer("✅ بازیکن اول (❌)!")
        await callback.message.answer(f"👤 {name} = ❌")
    elif game["player_o"] is None:
        game["player_o"] = user_id
        await callback.answer("✅ بازیکن دوم (⭕)!")
        await callback.message.answer(f"👤 {name} = ⭕")
        game["status"] = "playing"
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except:
            pass
        await callback.message.answer(
            "🎮 **شروع شد!** نوبت ❌:",
            reply_markup=get_doz_keyboard(game["board"], chat_id)
        )

@dp.callback_query(lambda c: c.data.startswith("doz_") and not c.data.startswith("doz_join_"))
async def handle_doz(callback: types.CallbackQuery):
    data = callback.data
    if data == "doz_ignore":
        return await callback.answer("پره!", show_alert=True)
    parts = data.split("_")
    if len(parts) != 4:
        return await callback.answer("نامعتبر.", show_alert=True)
    _, chat_id_str, board_str, idx_str = parts
    chat_id = safe_int(chat_id_str)
    idx = safe_int(idx_str)
    user_id = callback.from_user.id
    if chat_id not in doz_games or doz_games[chat_id]["status"] != "playing":
        return await callback.answer("در حال انجام نیست.", show_alert=True)
    game = doz_games[chat_id]
    if game["turn"] == "X" and user_id != game["player_x"]:
        return await callback.answer("نوبت شما نیست!", show_alert=True)
    if game["turn"] == "O" and user_id != game["player_o"]:
        return await callback.answer("نوبت شما نیست!", show_alert=True)
    board = list(board_str)
    if board[idx] != "-":
        return await callback.answer("پره!", show_alert=True)
    board[idx] = game["turn"]
    new_board_str = "".join(board)
    game["board"] = new_board_str
    winner = check_doz_winner(new_board_str)
    if winner:
        game["status"] = "ended"
        if winner == "Draw":
            text = "🤝 مساوی!"
        else:
            text = f"🎉 بازیکن {'❌' if winner == 'X' else '⭕'} برنده شد! 🏆"
            wid = game["player_x"] if winner == "X" else game["player_o"]
            add_score(wid, 2)
        await callback.message.edit_text(text, reply_markup=get_doz_keyboard(new_board_str, chat_id))
        del doz_games[chat_id]
        return await callback.answer()
    game["turn"] = "O" if game["turn"] == "X" else "X"
    np = "❌" if game["turn"] == "X" else "⭕"
    await callback.message.edit_text(f"🎮 نوبت **{np}**:", reply_markup=get_doz_keyboard(new_board_str, chat_id))
    await callback.answer()

# ================== ۲. سنگ کاغذ قیچی ==================
RPS_CHOICES = {"rock": "✊", "paper": "✋", "scissors": "✌️"}
RPS_WINS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}

def get_rps_keyboard(chat_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✊ سنگ", callback_data=f"rps_pick_{chat_id}_rock")],
        [InlineKeyboardButton(text="✋ کاغذ", callback_data=f"rps_pick_{chat_id}_paper")],
        [InlineKeyboardButton(text="✌️ قیچی", callback_data=f"rps_pick_{chat_id}_scissors")]
    ])

@dp.message(Command("rps"))
async def start_rps(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in rps_games and rps_games[chat_id]["status"] in ("waiting", "playing"):
        return await message.answer("⚠️ یه بازی در حال اجراست!")
    rps_games[chat_id] = {"status": "waiting", "players": {}, "choices": {}}
    await message.answer(
        "✊✋✌️ **سنگ کاغذ قیچی!**\n\n۲ نفر لازمه.\n🛑 لغو: `/cancel_rps`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم! (0/2)", callback_data=f"rps_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_rps"))
async def cancel_rps(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in rps_games:
        return await message.answer("❌ بازی‌ای در جریان نیست.")
    del rps_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("rps_join_"))
async def join_rps(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in rps_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = rps_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])}/2)")
    if len(game["players"]) == 2:
        game["status"] = "playing"
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except:
            pass
        names = list(game["players"].values())
        await callback.message.answer(
            f"🎮 **شروع شد!**\n👤 {names[0]} vs 👤 {names[1]}\n\nهر دو انتخاب کنید (مخفی می‌مونه):",
            reply_markup=get_rps_keyboard(chat_id)
        )
    else:
        try:
            await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"🙋‍♂️ ({len(game['players'])}/2)", callback_data=f"rps_join_{chat_id}")]
            ]))
        except:
            pass

@dp.callback_query(lambda c: c.data.startswith("rps_pick_"))
async def handle_rps_pick(callback: types.CallbackQuery):
    data = callback.data.split("_")
    chat_id = safe_int(data[2])
    choice = data[3]
    user_id = callback.from_user.id
    if chat_id not in rps_games or rps_games[chat_id]["status"] != "playing":
        return await callback.answer("در حال انجام نیست.", show_alert=True)
    game = rps_games[chat_id]
    if user_id not in game["players"]:
        return await callback.answer("شما در بازی نیستید!", show_alert=True)
    if user_id in game["choices"]:
        return await callback.answer("قبلاً انتخاب کردید!", show_alert=True)
    game["choices"][user_id] = choice
    emoji = RPS_CHOICES[choice]
    if len(game["choices"]) == 2:
        game["status"] = "ended"
        p1, p2 = list(game["players"].keys())
        c1, c2 = game["choices"][p1], game["choices"][p2]
        if c1 == c2:
            winner_id = None
        elif RPS_WINS[c1] == c2:
            winner_id = p1
        else:
            winner_id = p2
        text = f"✊✋✌️ **نتیجه:**\n\n👤 {game['players'][p1]}: {RPS_CHOICES[c1]}\n👤 {game['players'][p2]}: {RPS_CHOICES[c2]}\n\n"
        if winner_id is None:
            text += "🤝 مساوی!"
        else:
            text += f"🏆 **{game['players'][winner_id]} برنده شد!**"
            add_score(winner_id, 2)
        await callback.answer(f"✅ {emoji}", show_alert=True)
        try:
            await callback.message.edit_text(text, reply_markup=None)
        except:
            await callback.message.answer(text)
        del rps_games[chat_id]
    else:
        await callback.answer(f"✅ {emoji}\nمنتظر بازیکن دیگر...", show_alert=True)

# ================== ۳. حدس عدد ==================
def get_guess_keyboard(chat_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔽 کمتر از ۲۵", callback_data=f"guess_{chat_id}_low")],
        [InlineKeyboardButton(text="🔼 ۲۶-۵۰", callback_data=f"guess_{chat_id}_mid1")],
        [InlineKeyboardButton(text="🔼 ۵۱-۷۵", callback_data=f"guess_{chat_id}_mid2")],
        [InlineKeyboardButton(text="🔼 بیشتر از ۷۵", callback_data=f"guess_{chat_id}_high")]
    ])

@dp.message(Command("guess"))
async def start_guess(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in guess_games and guess_games[chat_id]["status"] == "playing":
        return await message.answer("⚠️ یه بازی در حال اجراست!")
    secret = random.randint(1, 100)
    guess_games[chat_id] = {"status": "playing", "secret": secret, "tries": 0, "player": None, "player_name": None}
    await message.answer(
        "🔢 **حدس عدد!** یه عدد بین ۱ تا ۱۰۰.\n\nاولین نفر بزنه:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من بازی می‌کنم!", callback_data=f"guess_join_{chat_id}")]
        ])
    )

@dp.callback_query(lambda c: c.data.startswith("guess_join_"))
async def join_guess(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in guess_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = guess_games[chat_id]
    if game["player"] is not None:
        return await callback.answer("یکی دیگه در حال بازیه!", show_alert=True)
    game["player"] = user_id
    game["player_name"] = name
    await callback.answer("✅ بازیکن شدی!")
    await callback.message.answer(f"👤 {name} بازی رو شروع کرد.")
    try:
        await bot.send_message(user_id, "🔢 حدس بزن:", reply_markup=get_guess_keyboard(chat_id))
    except:
        await callback.message.answer("⚠️ اول ربات رو در PV استارت کن!")

@dp.callback_query(lambda c: c.data.startswith("guess_") and not c.data.startswith("guess_join_"))
async def handle_guess(callback: types.CallbackQuery):
    data = callback.data.split("_")
    chat_id = safe_int(data[1])
    rt = data[2]
    user_id = callback.from_user.id
    if chat_id not in guess_games or guess_games[chat_id]["status"] != "playing":
        return await callback.answer("در حال انجام نیست.", show_alert=True)
    game = guess_games[chat_id]
    if game["player"] != user_id:
        return await callback.answer("این بازی برای شما نیست!", show_alert=True)
    secret = game["secret"]
    game["tries"] += 1
    correct = False
    if rt == "low" and 1 <= secret <= 25: correct = True
    elif rt == "mid1" and 26 <= secret <= 50: correct = True
    elif rt == "mid2" and 51 <= secret <= 75: correct = True
    elif rt == "high" and 76 <= secret <= 100: correct = True
    if correct:
        game["status"] = "ended"
        await callback.message.edit_text(f"🎉 آفرین! عدد {secret} بود. در {game['tries']} تلاش! 🏆", reply_markup=None)
        await bot.send_message(chat_id, f"🏆 **{game['player_name']} برنده شد!** عدد {secret} بود.")
        add_score(user_id, 3)
        del guess_games[chat_id]
    else:
        if secret > {"low": 25, "mid1": 50, "mid2": 75}.get(rt, 100):
            hint = "🔼 بزرگتره!"
        else:
            hint = "🔽 کوچیکتره!"
        await callback.message.edit_text(f"❌ {hint}\nدوباره:", reply_markup=get_guess_keyboard(chat_id))
    await callback.answer()

# ================== ۴. تاس ==================
DICE_EMOJI = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}

@dp.message(Command("dice"))
async def start_dice(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in dice_games and dice_games[chat_id]["status"] == "waiting":
        return await message.answer("⚠️ یه بازی تاس در جریانه!")
    dice_games[chat_id] = {"status": "waiting", "players": {}, "results": {}}
    await message.answer(
        "🎲 **تاس!**\n\nهر کسی یه تاس می‌ندازه، بالاترین برنده‌ست!\n🛑 شروع: `/roll`\n🛑 لغو: `/cancel_dice`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم! (0)", callback_data=f"dice_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_dice"))
async def cancel_dice(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in dice_games:
        return await message.answer("❌ بازی‌ای در جریان نیست.")
    del dice_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("dice_join_"))
async def join_dice(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in dice_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = dice_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])})")
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🙋‍♂️ ({len(game['players'])})", callback_data=f"dice_join_{chat_id}")]
        ]))
    except:
        pass

@dp.message(Command("roll"))
async def roll_dice(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in dice_games or dice_games[chat_id]["status"] != "waiting":
        return await message.answer("❌ بازی‌ای در حال ثبت‌نام نیست.")
    game = dice_games[chat_id]
    if len(game["players"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر لازمه!")
    game["status"] = "playing"
    for uid in game["players"].keys():
        game["results"][uid] = random.randint(1, 6)
    max_val = max(game["results"].values())
    winners = [uid for uid, v in game["results"].items() if v == max_val]
    text = "🎲 **نتیجه:**\n\n"
    for uid, name in game["players"].items():
        text += f"👤 {name}: {DICE_EMOJI[game['results'][uid]]} ({game['results'][uid]})\n"
    text += "\n"
    if len(winners) == 1:
        text += f"🏆 **{game['players'][winners[0]]} برنده شد!** 🎉"
        add_score(winners[0], 2)
    else:
        text += f"🤝 مساوی: " + "، ".join(game['players'][w] for w in winners)
        for w in winners:
            add_score(w, 1)
    await message.answer(text)
    del dice_games[chat_id]

# ================== ۵. کوییز ==================
QUIZ_QUESTIONS = [
    {"q": "پایتخت ایران؟", "options": ["تهران", "اصفهان", "شیراز", "مشهد"], "ans": 0},
    {"q": "۲ + ۳ × ۴ =", "options": ["۲۰", "۱۴", "۲۴", "۱۰"], "ans": 1},
    {"q": "بزرگترین سیاره؟", "options": ["زمین", "مریخ", "مشتری", "زحل"], "ans": 2},
    {"q": "زبان برای هوش مصنوعی؟", "options": ["جاوا", "پایتون", "PHP", "C"], "ans": 1},
    {"q": "آب در چند درجه می‌جوشد؟", "options": ["۵۰", "۷۵", "۱۰۰", "۱۲۰"], "ans": 2},
    {"q": "پرجمیت‌ترین کشور؟", "options": ["چین", "هند", "آمریکا", "اندونزی"], "ans": 1},
    {"q": "نویسنده بوف کور؟", "options": ["صادق هدایت", "شاملو", "دانشور", "گلشیری"], "ans": 0},
    {"q": "زبان برنامه‌نویسی نیست؟", "options": ["پایتون", "جاوا", "HTML", "گو"], "ans": 2},
]

@dp.message(Command("quiz"))
async def start_quiz(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    q = random.choice(QUIZ_QUESTIONS)
    quiz_games[chat_id] = {"q": q, "answered": set()}
    kb = [[InlineKeyboardButton(text=opt, callback_data=f"quiz_{chat_id}_{i}")] for i, opt in enumerate(q["options"])]
    await message.answer(f"🧠 **کوییز!**\n\n❓ {q['q']}", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(lambda c: c.data.startswith("quiz_"))
async def handle_quiz(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    chat_id = safe_int(parts[1])
    ans = safe_int(parts[2])
    user_id = callback.from_user.id
    if chat_id not in quiz_games:
        return await callback.answer("منقضی شده.", show_alert=True)
    game = quiz_games[chat_id]
    if user_id in game["answered"]:
        return await callback.answer("قبلاً جواب دادی!", show_alert=True)
    game["answered"].add(user_id)
    q = game["q"]
    if ans == q["ans"]:
        add_score(user_id, 1)
        await callback.answer("✅ درست! +۱ امتیاز", show_alert=True)
    else:
        await callback.answer(f"❌ درست: {q['options'][q['ans']]}", show_alert=True)

# ================== ۶. حدس کلمه ==================
WORD_LIST = ["کتاب", "دریا", "خورشید", "ماه", "ستاره", "باران", "برف", "ابر", "کوه", "جنگل"]

@dp.message(Command("word"))
async def start_word(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in word_games and word_games[chat_id]["status"] == "playing":
        return await message.answer("⚠️ یه بازی در حال اجراست!")
    word = random.choice(WORD_LIST)
    display = " ".join("_" for _ in word)
    word_games[chat_id] = {"status": "playing", "word": word, "display": display, "tries": 0, "player": None, "player_name": None}
    await message.answer(
        f"📝 **حدس کلمه!** کلمه {len(word)} حرفی.\n\nاولین نفر بزنه:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من بازی می‌کنم!", callback_data=f"word_join_{chat_id}")]
        ])
    )

@dp.callback_query(lambda c: c.data.startswith("word_join_"))
async def join_word(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in word_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = word_games[chat_id]
    if game["player"] is not None:
        return await callback.answer("یکی دیگه در حال بازیه!", show_alert=True)
    game["player"] = user_id
    game["player_name"] = name
    await callback.answer("✅ بازیکن شدی!")
    await callback.message.answer(f"👤 {name} بازی رو شروع کرد.")
    try:
        await bot.send_message(user_id, f"📝 کلمه: {game['display']}\n\nحدس بزن:")
    except:
        await callback.message.answer("⚠️ اول ربات رو در PV استارت کن!")

@dp.message(lambda m: m.chat.type == "private" and m.text and not m.text.startswith("/"))
async def handle_word_guess(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip()
    found = None
    for cid, game in word_games.items():
        if game["player"] == user_id and game["status"] == "playing":
            found = cid
            break
    if not found:
        return
    game = word_games[found]
    game["tries"] += 1
    if text == game["word"]:
        game["status"] = "ended"
        await message.answer(f"🎉 آفرین! «{game['word']}» بود! ({game['tries']} تلاش)")
        await bot.send_message(found, f"🏆 **{game['player_name']} کلمه «{game['word']}» رو حدس زد!**")
        add_score(user_id, 3)
        del word_games[found]
    else:
        await message.answer(f"❌ اشتباه! تلاش: {game['tries']}")

# ================== ۷. قرعه‌کشی ==================
@dp.message(Command("lottery"))
async def start_lottery(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in lottery_games and lottery_games[chat_id]["status"] == "waiting":
        return await message.answer("⚠️ یه قرعه‌کشی در جریانه!")
    lottery_games[chat_id] = {"status": "waiting", "players": {}}
    await message.answer(
        "🎁 **قرعه‌کشی!**\n\nهر تعداد نفر شرکت کنن!\n🛑 برنده: `/draw`\n🛑 لغو: `/cancel_lottery`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎟️ من هستم! (0)", callback_data=f"lottery_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_lottery"))
async def cancel_lottery(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in lottery_games:
        return await message.answer("❌ در جریان نیست.")
    del lottery_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("lottery_join_"))
async def join_lottery(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in lottery_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = lottery_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً شرکت کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("🎟️ شرکت کردید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])})")
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🎟️ ({len(game['players'])})", callback_data=f"lottery_join_{chat_id}")]
        ]))
    except:
        pass

@dp.message(Command("draw"))
async def draw_lottery(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in lottery_games or lottery_games[chat_id]["status"] != "waiting":
        return await message.answer("❌ در جریان نیست.")
    game = lottery_games[chat_id]
    if len(game["players"]) < 1:
        return await message.answer("⚠️ حداقل ۱ نفر!")
    game["status"] = "ended"
    wid = random.choice(list(game["players"].keys()))
    await message.answer(
        f"🎉 **قرعه‌کشی!**\n\n👥 {len(game['players'])} نفر\n🎟️ برنده: **{game['players'][wid]}**\n\n🏆 تبریک! 🎊"
    )
    add_score(wid, 3)
    del lottery_games[chat_id]

# ================== ۸. اسلات ==================
SLOT_SYMBOLS = ["🍒", "🍋", "🍇", "🔔", "⭐", "💎"]
SLOT_MULT = {"🍒": 1, "🍋": 2, "🍇": 3, "🔔": 4, "⭐": 5, "💎": 10}

@dp.message(Command("slot"))
async def start_slot(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in slot_games:
        return await message.answer("⚠️ اسلات در جریانه!")
    fixed = [random.choice(SLOT_SYMBOLS) for _ in range(3)]
    slot_games[chat_id] = {"spins": 0, "fixed": fixed}
    await message.answer(
        f"🎰 **اسلات!**\n\nنتیجه این دور ثابت: {' | '.join(fixed)}\n\n🛑 لغو: `/cancel_slot`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎰 بچرخون!", callback_data=f"slot_spin_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_slot"))
async def cancel_slot(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in slot_games:
        return await message.answer("❌ در جریان نیست.")
    del slot_games[chat_id]
    await message.answer("🛑 بسته شد.")

@dp.callback_query(lambda c: c.data.startswith("slot_spin_"))
async def spin_slot(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in slot_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = slot_games[chat_id]
    game["spins"] += 1
    result = game["fixed"]
    display = " | ".join(result)
    is_win = result[0] == result[1] == result[2]
    if is_win:
        pts = SLOT_MULT[result[0]]
        add_score(user_id, pts)
        await callback.answer(f"🎉 برنده! +{pts}", show_alert=True)
    else:
        await callback.answer("😢 نشد!", show_alert=True)
    await bot.send_message(
        chat_id,
        f"🎰 **اسلات** #{game['spins']}\n👤 {name}\n\n  {display}\n\n" +
        ("🎉 برنده!" if is_win else "😢 نشد!"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎰 بچرخون!", callback_data=f"slot_spin_{chat_id}")]
        ])
    )

# ================== ۹. شیر یا خط ==================
@dp.message(Command("coin"))
async def start_coin(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in coin_games and coin_games[chat_id]["status"] == "playing":
        return await message.answer("⚠️ شیر یا خط در جریانه!")
    fixed = random.choice(["heads", "tails"])
    coin_games[chat_id] = {"status": "playing", "player": None, "player_name": None, "wins": 0, "losses": 0, "fixed": fixed, "players": {}}
    await message.answer(
        f"🪙 **شیر یا خط!**\n\nنتیجه این دور ثابت.\n🛑 لغو: `/cancel_coin`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من بازی می‌کنم!", callback_data=f"coin_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_coin"))
async def cancel_coin(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in coin_games:
        return await message.answer("❌ در جریان نیست.")
    del coin_games[chat_id]
    await message.answer("🛑 بسته شد.")

@dp.callback_query(lambda c: c.data.startswith("coin_join_"))
async def join_coin(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in coin_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = coin_games[chat_id]
    if user_id in game.get("players", {}):
        return await callback.answer("قبلاً بازی کردید!", show_alert=True)
    if "players" not in game:
        game["players"] = {}
    game["players"][user_id] = name
    game["player"] = user_id
    game["player_name"] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد.")
    try:
        await bot.send_message(
            user_id,
            "🪙 حدس بزن:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🦁 شیر", callback_data=f"coin_pick_{chat_id}_heads")],
                [InlineKeyboardButton(text="🐍 خط", callback_data=f"coin_pick_{chat_id}_tails")]
            ])
        )
    except:
        await callback.message.answer("⚠️ اول ربات رو در PV استارت کن!")

@dp.callback_query(lambda c: c.data.startswith("coin_pick_"))
async def handle_coin_pick(callback: types.CallbackQuery):
    data = callback.data.split("_")
    chat_id = safe_int(data[2])
    guess = data[3]
    user_id = callback.from_user.id
    if chat_id not in coin_games or coin_games[chat_id]["status"] != "playing":
        return await callback.answer("در حال انجام نیست.", show_alert=True)
    game = coin_games[chat_id]
    if game["player"] != user_id:
        return await callback.answer("این بازی برای شما نیست!", show_alert=True)
    result = game["fixed"]
    result_emoji = "🦁 شیر" if result == "heads" else "🐍 خط"
    guess_emoji = "🦁 شیر" if guess == "heads" else "🐍 خط"
    is_win = guess == result
    if is_win:
        add_score(user_id, 2)
        await callback.answer("🎉 برنده! +۲", show_alert=True)
        await bot.send_message(chat_id, f"🎉 **{game['player_name']} برنده!** {result_emoji} (+۲)")
    else:
        await callback.answer("😢 نشد!", show_alert=True)
    result_text = f"🪙 نتیجه: {result_emoji}\n✅ حدس: {guess_emoji}\n\n" + ("🎉 درست!" if is_win else "😢 اشتباه!")
    try:
        await callback.message.edit_text(result_text + "\n\n🔄 دوباره:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🦁 شیر", callback_data=f"coin_pick_{chat_id}_heads")],
            [InlineKeyboardButton(text="🐍 خط", callback_data=f"coin_pick_{chat_id}_tails")]
        ]))
    except:
        pass

# ================== ۱۰. گردونه ==================
WHEEL_PRIZES = [
    ("🍒 گیلاس", 1), ("🍋 لیمو", 1), ("🍇 انگور", 2), ("🔔 زنگ", 2),
    ("⭐ ستاره", 3), ("💎 الماس", 5), ("😢 هیچی", 0),
]

@dp.message(Command("wheel"))
async def start_wheel(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in wheel_games:
        return await message.answer("⚠️ گردونه در جریانه!")
    prize_name, pts = random.choice(WHEEL_PRIZES)
    wheel_games[chat_id] = {"spins": 0, "prize": prize_name, "points": pts, "winners": set()}
    await message.answer(
        f"🎡 **گردونه!**\n\nجایزه این دور ثابت.\n🛑 لغو: `/cancel_wheel`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎡 بچرخون!", callback_data=f"wheel_spin_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_wheel"))
async def cancel_wheel(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in wheel_games:
        return await message.answer("❌ در جریان نیست.")
    del wheel_games[chat_id]
    await message.answer("🛑 بسته شد.")

@dp.callback_query(lambda c: c.data.startswith("wheel_spin_"))
async def spin_wheel(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in wheel_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = wheel_games[chat_id]
    if user_id in game["winners"]:
        return await callback.answer("شما قبلاً این دور جایزه گرفتید!", show_alert=True)
    game["winners"].add(user_id)
    game["spins"] += 1
    prize = game["prize"]
    pts = game["points"]
    if pts > 0:
        add_score(user_id, pts)
        await callback.answer(f"🎉 {prize}! +{pts}", show_alert=True)
    else:
        await callback.answer("😢 هیچی!", show_alert=True)
    await bot.send_message(
        chat_id,
        f"🎡 **گردونه** #{game['spins']}\n👤 {name}\n\n🎁 {prize}\n" + (f"💰 +{pts}" if pts > 0 else "😢 هیچی"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎡 بچرخون!", callback_data=f"wheel_spin_{chat_id}")]
        ])
    )

# ================== ۱۱. دوئل ==================
@dp.message(Command("duel"))
async def start_duel(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in duel_games and duel_games[chat_id]["status"] in ("waiting", "playing"):
        return await message.answer("⚠️ دوئل در جریانه!")
    duel_games[chat_id] = {"status": "waiting", "players": {}}
    await message.answer(
        "⚔️ **دوئل!**\n\nسریع‌ترین کلیک برنده!\n🛑 لغو: `/cancel_duel`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم! (0/2)", callback_data=f"duel_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_duel"))
async def cancel_duel(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in duel_games:
        return await message.answer("❌ در جریان نیست.")
    del duel_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("duel_join_"))
async def join_duel(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in duel_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = duel_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])}/2)")
    if len(game["players"]) == 2:
        game["status"] = "playing"
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except:
            pass
        names = list(game["players"].values())
        await callback.message.answer(
            f"⚔️ **شروع شد!**\n👤 {names[0]} vs 👤 {names[1]}\n\n🔫 سریع‌ترین کلیک!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔫 شلیک!", callback_data=f"duel_shoot_{chat_id}")]
            ])
        )
    else:
        try:
            await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"🙋‍♂️ ({len(game['players'])}/2)", callback_data=f"duel_join_{chat_id}")]
            ]))
        except:
            pass

@dp.callback_query(lambda c: c.data.startswith("duel_shoot_"))
async def handle_duel_shoot(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in duel_games or duel_games[chat_id]["status"] != "playing":
        return await callback.answer("در حال انجام نیست.", show_alert=True)
    game = duel_games[chat_id]
    if user_id not in game["players"]:
        return await callback.answer("شما در دوئل نیستید!", show_alert=True)
    game["status"] = "ended"
    add_score(user_id, 3)
    await callback.answer("🎉 برنده! +۳", show_alert=True)
    try:
        await callback.message.edit_text(f"⚔️ **{name} برنده شد!** 🏆 +۳", reply_markup=None)
    except:
        pass
    del duel_games[chat_id]

# ================== ۱۲. هدف‌گیری ==================
@dp.message(Command("target"))
async def start_target(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in target_games:
        return await message.answer("⚠️ هدف‌گیری در جریانه!")
    target_games[chat_id] = {"status": "waiting", "target": random.randint(1, 100), "players": {}, "guesses": {}}
    await message.answer(
        "🎯 **هدف‌گیری!**\n\nیه عدد حدس بزنید. نزدیک‌ترین برنده!\n🛑 شروع: `/shoot`\n🛑 لغو: `/cancel_target`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 من هستم! (0)", callback_data=f"target_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_target"))
async def cancel_target(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in target_games:
        return await message.answer("❌ در جریان نیست.")
    del target_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("target_join_"))
async def join_target(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in target_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = target_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])})")
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🎯 ({len(game['players'])})", callback_data=f"target_join_{chat_id}")]
        ]))
    except:
        pass

@dp.message(Command("shoot"))
async def shoot_target(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in target_games or target_games[chat_id]["status"] != "waiting":
        return await message.answer("❌ در حال ثبت‌نام نیست.")
    game = target_games[chat_id]
    if len(game["players"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر!")
    game["status"] = "playing"
    target = game["target"]
    for uid in game["players"].keys():
        game["guesses"][uid] = random.randint(1, 100)
    closest = min(game["guesses"].items(), key=lambda x: abs(x[1] - target))[0]
    text = f"🎯 **هدف: {target}**\n\n"
    for uid, guess in game["guesses"].items():
        diff = abs(guess - target)
        emoji = "🏆" if uid == closest else "•"
        text += f"{emoji} {game['players'][uid]}: {guess} (فاصله: {diff})\n"
    text += f"\n🏆 **{game['players'][closest]} برنده!**"
    add_score(closest, 3)
    await message.answer(text)
    del target_games[chat_id]

# ================== ۱۳. بلک‌جک ==================
@dp.message(Command("blackjack"))
async def start_blackjack(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in blackjack_games:
        return await message.answer("⚠️ بلک‌جک در جریانه!")
    blackjack_games[chat_id] = {"status": "waiting", "players": {}, "scores": {}}
    await message.answer(
        "🃏 **بلک‌جک!**\n\nنزدیک‌ترین به ۲۱ (بدون رد شدن) برنده!\n🛑 شروع: `/deal`\n🛑 لغو: `/cancel_blackjack`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🃏 من هستم! (0)", callback_data=f"bj_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_blackjack"))
async def cancel_blackjack(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in blackjack_games:
        return await message.answer("❌ در جریان نیست.")
    del blackjack_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("bj_join_"))
async def join_blackjack(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in blackjack_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = blackjack_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])})")
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🃏 ({len(game['players'])})", callback_data=f"bj_join_{chat_id}")]
        ]))
    except:
        pass

@dp.message(Command("deal"))
async def deal_blackjack(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in blackjack_games or blackjack_games[chat_id]["status"] != "waiting":
        return await message.answer("❌ در حال ثبت‌نام نیست.")
    game = blackjack_games[chat_id]
    if len(game["players"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر!")
    game["status"] = "playing"
    for uid in game["players"].keys():
        game["scores"][uid] = random.randint(1, 11) + random.randint(1, 11)
    valid = {uid: s for uid, s in game["scores"].items() if s <= 21}
    text = "🃏 **نتیجه:**\n\n"
    for uid, s in game["scores"].items():
        text += f"👤 {game['players'][uid]}: {s} {'✅' if s <= 21 else '❌'}\n"
    if valid:
        winner = max(valid.items(), key=lambda x: x[1])[0]
        text += f"\n🏆 **{game['players'][winner]} برنده!** ({valid[winner]})"
        add_score(winner, 3)
    else:
        text += "\n🤝 همه رد شدن!"
    await message.answer(text)
    del blackjack_games[chat_id]

# ================== ۱۴. معما ==================
RIDDLES = [
    {"q": "هر چه ازش بگیری بزرگ‌تر می‌شه؟", "a": "چاله"},
    {"q": "سر داره ولی مو نداره؟", "a": "کبریت"},
    {"q": "صبح چهار پا، ظهر دو پا، شب سه پا؟", "a": "انسان"},
]

@dp.message(Command("riddle"))
async def start_riddle(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in riddle_games:
        return await message.answer("⚠️ معما در جریانه!")
    r = random.choice(RIDDLES)
    riddle_games[chat_id] = {"status": "waiting", "riddle": r, "players": {}, "answered": set()}
    await message.answer(
        f"🧩 **معما!**\n\n❓ {r['q']}\n\nجواب رو توی PV بفرستید!\n🛑 لغو: `/cancel_riddle`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم!", callback_data=f"riddle_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_riddle"))
async def cancel_riddle(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in riddle_games:
        return await message.answer("❌ در جریان نیست.")
    del riddle_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("riddle_join_"))
async def join_riddle(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in riddle_games:
        return await callback.answer("معما وجود نداره.", show_alert=True)
    game = riddle_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! جواب رو توی PV بفرستید.")

@dp.message(lambda m: m.chat.type == "private" and m.text and not m.text.startswith("/"))
async def answer_riddle(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip()
    for cid, game in riddle_games.items():
        if user_id in game["players"] and user_id not in game["answered"]:
            game["answered"].add(user_id)
            if text == game["riddle"]["a"]:
                add_score(user_id, 3)
                await message.answer("🎉 درست! +۳")
                await bot.send_message(cid, f"🏆 **{game['players'][user_id]} جواب درست رو داد!**")
            else:
                await message.answer("❌ اشتباه! دوباره.")
            return

# ================== ۱۵. نظرسنجی ==================
@dp.message(Command("poll"))
async def start_poll(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in poll_games:
        return await message.answer("⚠️ نظرسنجی در جریانه!")
    poll_games[chat_id] = {"votes": {"A": set(), "B": set()}, "players": {}}
    await message.answer(
        "📊 **نظرسنجی!**\n\nگزینه A یا B؟\n🛑 نتیجه: `/result`\n🛑 لغو: `/cancel_poll`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🅰️ گزینه A", callback_data=f"poll_A_{chat_id}")],
            [InlineKeyboardButton(text="🅱️ گزینه B", callback_data=f"poll_B_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_poll"))
async def cancel_poll(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in poll_games:
        return await message.answer("❌ در جریان نیست.")
    del poll_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("poll_"))
async def vote_poll(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    choice = parts[1]
    chat_id = safe_int(parts[2])
    user_id = callback.from_user.id
    if chat_id not in poll_games:
        return await callback.answer("نظرسنجی وجود نداره.", show_alert=True)
    game = poll_games[chat_id]
    game["votes"]["A"].discard(user_id)
    game["votes"]["B"].discard(user_id)
    game["votes"][choice].add(user_id)
    game["players"][user_id] = get_name(callback.from_user)
    await callback.answer(f"✅ رأی به {choice}!")

@dp.message(Command("result"))
async def result_poll(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in poll_games:
        return await message.answer("❌ در جریان نیست.")
    game = poll_games[chat_id]
    a = len(game["votes"]["A"])
    b = len(game["votes"]["B"])
    winner = "A" if a > b else ("B" if b > a else "مساوی")
    await message.answer(
        f"📊 **نتیجه:**\n\n🅰️ A: {a}\n🅱️ B: {b}\n\n🏆 **{winner}**" if winner != "مساوی" else f"📊 A: {a} | B: {b}\n🤝 مساوی!"
    )
    del poll_games[chat_id]

# ================== ۱۶. تاس شرطی ==================
@dp.message(Command("betdice"))
async def start_betdice(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in bet_dice_games:
        return await message.answer("⚠️ تاس شرطی در جریانه!")
    fixed = random.randint(1, 6)
    bet_dice_games[chat_id] = {"fixed": fixed, "players": {}, "guesses": {}}
    await message.answer(
        "🎲 **تاس شرطی!**\n\nعدد ۱-۶ حدس بزنید. درست بگید برنده!\n🛑 شروع: `/betroll`\n🛑 لغو: `/cancel_betdice`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎲 من هستم! (0)", callback_data=f"bet_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_betdice"))
async def cancel_betdice(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in bet_dice_games:
        return await message.answer("❌ در جریان نیست.")
    del bet_dice_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("bet_join_"))
async def join_betdice(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in bet_dice_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = bet_dice_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! عدد 1-6 رو توی PV بفرستید.")

@dp.message(lambda m: m.chat.type == "private" and m.text and m.text.strip() in ["1","2","3","4","5","6"])
async def guess_betdice(message: types.Message):
    user_id = message.from_user.id
    guess = int(message.text.strip())
    for chat_id, game in bet_dice_games.items():
        if user_id in game["players"] and user_id not in game["guesses"]:
            game["guesses"][user_id] = guess
            await message.answer("✅ ثبت شد.")
            return

@dp.message(Command("betroll"))
async def betroll(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in bet_dice_games:
        return await message.answer("❌ در جریان نیست.")
    game = bet_dice_games[chat_id]
    if len(game["guesses"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر باید حدس بزنن!")
    fixed = game["fixed"]
    text = f"🎲 **عدد: {fixed}**\n\n"
    winners = []
    for uid, guess in game["guesses"].items():
        emoji = "🏆" if guess == fixed else "❌"
        text += f"{emoji} {game['players'][uid]}: {guess}\n"
        if guess == fixed:
            winners.append(uid)
    if winners:
        text += f"\n🎉 برنده(ها): " + "، ".join(game['players'][w] for w in winners)
        for w in winners:
            add_score(w, 3)
    else:
        text += "\n😢 هیچ‌کس درست حدس نزد!"
    await message.answer(text)
    del bet_dice_games[chat_id]

# ================== ۱۷. حدس گروهی ==================
@dp.message(Command("groupguess"))
async def start_group_guess(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in group_guess_games:
        return await message.answer("⚠️ در جریانه!")
    secret = random.randint(1, 100)
    group_guess_games[chat_id] = {"secret": secret, "players": {}, "guesses": {}}
    await message.answer(
        "🔢 **حدس گروهی!**\n\nعدد ۱-۱۰۰. نزدیک‌ترین برنده!\n🛑 شروع: `/groupresult`\n🛑 لغو: `/cancel_groupguess`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔢 من هستم! (0)", callback_data=f"gg_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_groupguess"))
async def cancel_groupguess(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in group_guess_games:
        return await message.answer("❌ در جریان نیست.")
    del group_guess_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("gg_join_"))
async def join_group_guess(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in group_guess_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = group_guess_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! عدد 1-100 رو توی PV بفرستید.")

@dp.message(lambda m: m.chat.type == "private" and m.text and m.text.strip().isdigit() and 1 <= int(m.text.strip()) <= 100)
async def guess_group_guess(message: types.Message):
    user_id = message.from_user.id
    guess = int(message.text.strip())
    for chat_id, game in group_guess_games.items():
        if user_id in game["players"] and user_id not in game["guesses"]:
            game["guesses"][user_id] = guess
            await message.answer("✅ ثبت شد.")
            return

@dp.message(Command("groupresult"))
async def group_result(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in group_guess_games:
        return await message.answer("❌ در جریان نیست.")
    game = group_guess_games[chat_id]
    if len(game["guesses"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر!")
    secret = game["secret"]
    closest = min(game["guesses"].items(), key=lambda x: abs(x[1] - secret))[0]
    text = f"🔢 **عدد: {secret}**\n\n"
    for uid, guess in game["guesses"].items():
        diff = abs(guess - secret)
        emoji = "🏆" if uid == closest else "•"
        text += f"{emoji} {game['players'][uid]}: {guess} (فاصله: {diff})\n"
    text += f"\n🏆 **{game['players'][closest]} برنده!**"
    add_score(closest, 3)
    await message.answer(text)
    del group_guess_games[chat_id]

# ================== ۱۸. حدس رنگ ==================
COLORS = ["🔴 قرمز", "🟢 سبز", "🔵 آبی", "🟡 زرد", "🟣 بنفش", "🟠 نارنجی"]

@dp.message(Command("color"))
async def start_color(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in color_games:
        return await message.answer("⚠️ در جریانه!")
    fixed = random.choice(COLORS)
    color_games[chat_id] = {"color": fixed, "players": {}, "guesses": {}}
    await message.answer(
        "🎨 **حدس رنگ!**\n\nیه رنگ انتخاب کنید.\n🛑 شروع: `/colorresult`\n🛑 لغو: `/cancel_color`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎨 من هستم! (0)", callback_data=f"color_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_color"))
async def cancel_color(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in color_games:
        return await message.answer("❌ در جریان نیست.")
    del color_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("color_join_"))
async def join_color(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in color_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = color_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! رنگ رو انتخاب کنید.")
    try:
        await bot.send_message(
            user_id,
            "🎨 رنگ رو انتخاب کن:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=c, callback_data=f"colorpick_{chat_id}_{i}")]
                for i, c in enumerate(COLORS)
            ])
        )
    except:
        pass

@dp.callback_query(lambda c: c.data.startswith("colorpick_"))
async def pick_color(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    chat_id = safe_int(parts[1])
    idx = safe_int(parts[2])
    user_id = callback.from_user.id
    if chat_id not in color_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    color_games[chat_id]["guesses"][user_id] = COLORS[idx]
    await callback.answer(f"✅ {COLORS[idx]} ثبت شد!")

@dp.message(Command("colorresult"))
async def color_result(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in color_games:
        return await message.answer("❌ در جریان نیست.")
    game = color_games[chat_id]
    if len(game["guesses"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر!")
    fixed = game["color"]
    text = f"🎨 **رنگ: {fixed}**\n\n"
    winners = []
    for uid, guess in game["guesses"].items():
        emoji = "🏆" if guess == fixed else "❌"
        text += f"{emoji} {game['players'][uid]}: {guess}\n"
        if guess == fixed:
            winners.append(uid)
    if winners:
        text += f"\n🎉 برنده: " + "، ".join(game['players'][w] for w in winners)
        for w in winners:
            add_score(w, 3)
    else:
        text += "\n😢 هیچ‌کس درست حدس نزد!"
    await message.answer(text)
    del color_games[chat_id]

# ================== ۱۹. کلمه‌سازی ==================
LETTERS = "ابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"

@dp.message(Command("wordbuild"))
async def start_wordbuild(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in wordbuild_games:
        return await message.answer("⚠️ در جریانه!")
    letters = "".join(random.sample(LETTERS, 7))
    wordbuild_games[chat_id] = {"letters": letters, "players": {}, "words": {}}
    await message.answer(
        f"📝 **کلمه‌سازی!**\n\nحروف: **{letters}**\n\nبیشترین کلمه رو بسازید!\n🛑 شروع: `/wordresult`\n🛑 لغو: `/cancel_wordbuild`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📝 من هستم! (0)", callback_data=f"wb_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_wordbuild"))
async def cancel_wordbuild(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in wordbuild_games:
        return await message.answer("❌ در جریان نیست.")
    del wordbuild_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("wb_join_"))
async def join_wordbuild(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in wordbuild_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = wordbuild_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! کلمه‌ها رو توی PV بفرستید.")

@dp.message(lambda m: m.chat.type == "private" and m.text and len(m.text.strip()) >= 2 and not m.text.startswith("/"))
async def word_wordbuild(message: types.Message):
    user_id = message.from_user.id
    word = message.text.strip()
    for chat_id, game in wordbuild_games.items():
        if user_id in game["players"]:
            if user_id not in game["words"]:
                game["words"][user_id] = set()
            game["words"][user_id].add(word)
            await message.answer(f"✅ «{word}» ثبت شد. ({len(game['words'][user_id])} کلمه)")
            return

@dp.message(Command("wordresult"))
async def wordbuild_result(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in wordbuild_games:
        return await message.answer("❌ در جریان نیست.")
    game = wordbuild_games[chat_id]
    if not game["words"]:
        return await message.answer("⚠️ هیچ‌کس کلمه نساخت!")
    max_c = max(len(w) for w in game["words"].values())
    winners = [uid for uid, w in game["words"].items() if len(w) == max_c]
    text = "📝 **نتیجه:**\n\n"
    for uid, w in game["words"].items():
        emoji = "🏆" if uid in winners else "•"
        text += f"{emoji} {game['players'][uid]}: {len(w)} کلمه\n"
    text += f"\n🏆 **" + "، ".join(game['players'][w] for w in winners) + "**"
    for w in winners:
        add_score(w, 3)
    await message.answer(text)
    del wordbuild_games[chat_id]

# ================== ۲۰. مسابقه سرعت ==================
@dp.message(Command("speed"))
async def start_speed(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in speed_games:
        return await message.answer("⚠️ در جریانه!")
    speed_games[chat_id] = {"status": "waiting", "players": {}}
    await message.answer(
        "🏁 **مسابقه سرعت!**\n\nسریع‌ترین کلیک!\n🛑 شروع: `/go`\n🛑 لغو: `/cancel_speed`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏁 من هستم! (0/2)", callback_data=f"speed_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_speed"))
async def cancel_speed(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in speed_games:
        return await message.answer("❌ در جریان نیست.")
    del speed_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("speed_join_"))
async def join_speed(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in speed_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = speed_games[chat_id]
    if game["status"] != "waiting":
        return await callback.answer("بسته شده!", show_alert=True)
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید!")
    await callback.message.answer(f"👤 {name} وارد شد. ({len(game['players'])}/2)")
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🏁 ({len(game['players'])}/2)", callback_data=f"speed_join_{chat_id}")]
        ]))
    except:
        pass

@dp.message(Command("go"))
async def go_speed(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in speed_games or speed_games[chat_id]["status"] != "waiting":
        return await message.answer("❌ در حال ثبت‌نام نیست.")
    game = speed_games[chat_id]
    if len(game["players"]) < 2:
        return await message.answer("⚠️ حداقل ۲ نفر!")
    game["status"] = "playing"
    names = list(game["players"].values())
    await message.answer(
        f"🏁 **شروع!**\n\n👤 {names[0]} vs 👤 {names[1]}\n\n🔫 سریع‌ترین!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏁 بزن!", callback_data=f"speed_click_{chat_id}")]
        ])
    )

@dp.callback_query(lambda c: c.data.startswith("speed_click_"))
async def click_speed(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in speed_games or speed_games[chat_id]["status"] != "playing":
        return await callback.answer("در جریان نیست.", show_alert=True)
    game = speed_games[chat_id]
    if user_id not in game["players"]:
        return await callback.answer("شما در مسابقه نیستید!", show_alert=True)
    game["status"] = "ended"
    add_score(user_id, 3)
    await callback.answer("🎉 برنده! +۳", show_alert=True)
    try:
        await callback.message.edit_text(f"🏁 **{name} برنده شد!** 🏆 +۳", reply_markup=None)
    except:
        pass
    del speed_games[chat_id]

# ================== ۲۱. حدس ایموجی ==================
EMOJI_QUESTIONS = [
    {"emoji": "🍎🍌🍇", "answer": "میوه"},
    {"emoji": "🐶🐱🐭", "answer": "حیوانات"},
    {"emoji": "🚗🚌🚑", "answer": "وسایل نقلیه"},
    {"emoji": "☀️🌙⭐", "answer": "آسمان"},
    {"emoji": "🌹🌷🌻", "answer": "گل"},
    {"emoji": "⚽🏀🎾", "answer": "ورزش"},
    {"emoji": "📱💻⌨️", "answer": "الکترونیک"},
]

@dp.message(Command("emoji"))
async def start_emoji(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id in emoji_games:
        return await message.answer("⚠️ در جریانه!")
    q = random.choice(EMOJI_QUESTIONS)
    emoji_games[chat_id] = {"q": q, "players": {}, "answered": set()}
    await message.answer(
        f"🎭 **حدس ایموجی!**\n\n**{q['emoji']}**\n\nجواب رو توی PV بفرستید!\n🛑 لغو: `/cancel_emoji`",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🙋‍♂️ من هستم!", callback_data=f"emoji_join_{chat_id}")]
        ])
    )

@dp.message(Command("cancel_emoji"))
async def cancel_emoji(message: types.Message):
    chat_id = message.chat.id
    await delete_command_message(message)
    if chat_id not in emoji_games:
        return await message.answer("❌ در جریان نیست.")
    del emoji_games[chat_id]
    await message.answer("🛑 لغو شد.")

@dp.callback_query(lambda c: c.data.startswith("emoji_join_"))
async def join_emoji(callback: types.CallbackQuery):
    chat_id = safe_int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    name = get_name(callback.from_user)
    if chat_id not in emoji_games:
        return await callback.answer("بازی وجود نداره.", show_alert=True)
    game = emoji_games[chat_id]
    if user_id in game["players"]:
        return await callback.answer("قبلاً ثبت‌نام کردید!", show_alert=True)
    game["players"][user_id] = name
    await callback.answer("✅ وارد شدید! جواب رو توی PV بفرستید.")

@dp.message(lambda m: m.chat.type == "private" and m.text and not m.text.startswith("/"))
async def answer_emoji(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip()
    for cid, game in emoji_games.items():
        if user_id in game["players"] and user_id not in game["answered"]:
            game["answered"].add(user_id)
            if text == game["q"]["answer"]:
                add_score(user_id, 3)
                await message.answer("🎉 درست! +۳")
                await bot.send_message(cid, f"🏆 **{game['players'][user_id]} جواب درست رو داد!**")
            else:
                await message.answer("❌ اشتباه! دوباره.")
            return

# ================== جدول امتیازات ==================
@dp.message(Command("leaderboard"))
async def leaderboard_cmd(message: types.Message):
    await delete_command_message(message)
    if not leaderboard:
        return await message.answer("📊 هنوز کسی امتیاز نگرفته!")
    sorted_lb = sorted(leaderboard.items(), key=lambda x: x[1], reverse=True)[:10]
    text = "🏆 **جدول امتیازات:**\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, score) in enumerate(sorted_lb, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} `{uid}` — {score} امتیاز\n"
    await message.answer(text)

@dp.message(Command("resetleaderboard"))
async def reset_leaderboard(message: types.Message):
    await delete_command_message(message)
    if message.from_user.id not in ADMIN_IDS:
        return await message.answer("❌ فقط ادمین!")
    global leaderboard
    leaderboard = {}
    save_leaderboard()
    await message.answer("🗑️ جدول پاک شد!")

# ================== main ==================
async def main():
    print("🎮 Games Bot Started!")
    print(f"امتیازات بارگذاری شد: {len(leaderboard)} کاربر")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
