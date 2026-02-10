from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

session = {
    "active": False,
    "start_balance": 0,
    "balance": 0,
    "base_bet": 0,
    "bet": 0,
    "loss_streak": 0
}

STOP_LOSS_PERCENT = 0.8
TAKE_PROFIT_PERCENT = 1.3
MAX_LOSS_STREAK = 3
MAX_BET_PERCENT = 0.05

LOSS_REDUCTION = {1: 0.7, 2: 0.5, 3: 0.3}

keyboard = ReplyKeyboardMarkup(
    [["✅ WIN", "❌ LOSS"], ["🚪 END SESSION"]],
    resize_keyboard=True
)

def calculate_bet():
    base = session["base_bet"]
    loss = session["loss_streak"]
    balance = session["balance"]

    multiplier = LOSS_REDUCTION.get(loss, 1)
    bet = base * multiplier
    max_allowed = balance * MAX_BET_PERCENT

    return round(min(bet, max_allowed), 2)

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "🎯 Aviator Discipline Bot\n\n"
        "/new — start session\n"
        "This bot protects your bankroll 💰"
    )

def new_session(update: Update, context: CallbackContext):
    session["active"] = "await_balance"
    update.message.reply_text("Enter starting balance:")

def handle(update: Update, context: CallbackContext):
    text = update.message.text

    if session["active"] == "await_balance":
        session["start_balance"] = float(text)
        session["balance"] = float(text)
        session["active"] = "await_bet"
        update.message.reply_text("Enter base bet amount:")
        return

    if session["active"] == "await_bet":
        session["base_bet"] = float(text)
        session["loss_streak"] = 0
        session["bet"] = calculate_bet()
        session["active"] = True

        update.message.reply_text(
            f"✅ Session started\n"
            f"Balance: {session['balance']}\n"
            f"Bet: {session['bet']}",
            reply_markup=keyboard
        )
        return

    if session["active"] is True:

        if text == "✅ WIN":
            session["balance"] += session["bet"]
            session["loss_streak"] = 0

        elif text == "❌ LOSS":
            session["balance"] -= session["bet"]
            session["loss_streak"] += 1

        elif text == "🚪 END SESSION":
            session["active"] = False
            update.message.reply_text(
                f"📊 Session ended\nFinal balance: {session['balance']}",
                reply_markup=None
            )
            return

        session["bet"] = calculate_bet()

        update.message.reply_text(
            f"Balance: {session['balance']}\nNext bet: {session['bet']}"
        )

        if session["balance"] <= session["start_balance"] * STOP_LOSS_PERCENT:
            update.message.reply_text("🚨 STOP-LOSS HIT! WALK AWAY.")
            session["active"] = False

        elif session["balance"] >= session["start_balance"] * TAKE_PROFIT_PERCENT:
            update.message.reply_text("🎉 TAKE-PROFIT HIT! CASH OUT.")
            session["active"] = False

        elif session["loss_streak"] >= MAX_LOSS_STREAK:
            update.message.reply_text("⚠️ LOSS STREAK! TAKE A BREAK.")
            session["active"] = False

def main():
    updater = Updater("8080217049:AAEiDLlH2067QDQ5oYWls315A7mKCB3KjGk", use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("new", new_session))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
