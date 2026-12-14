import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

# এখানে আপনার @BotFather থেকে পাওয়া বট টোকেনটি বসান
BOT_TOKEN = "9203334337:AAEjcn-XQxl80AzcFVedP-cABEiQv8wk6ps"

# লগিং কনফিগারেশন
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Conversation states
WAITING_FEEDBACK = 1


def main_menu_keyboard() -> InlineKeyboardMarkup:
  keyboard = [
      [
          InlineKeyboardButton("সার্ভিস তথ্য", callback_data="menu_services"),
          InlineKeyboardButton(
              "সাপোর্ট ও যোগাযোগ", callback_data="menu_support"
          ),
      ],
      [
          InlineKeyboardButton(
              "মতামত পাঠান (/feedback)", callback_data="menu_feedback"
          )
      ],
  ]
  return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  user = update.effective_user
  name = user.first_name if user and user.first_name else "সম্মানিত ইউজার"

  text = (
      f"স্বাগতম, <b>{name}</b>!\n\n"
      "আমাদের অফিসিয়াল টেলিগ্রাম বটে আপনাকে স্বাগতম। নিচের মেনু থেকে প্রয়োজনীয়"
      " অপশন নির্বাচন করুন অথবা /help কমান্ড ব্যবহার করুন।"
  )
  await update.message.reply_text(
      text,
      parse_mode=ParseMode.HTML,
      reply_markup=main_menu_keyboard(),
  )


async def help_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
  text = (
      "<b>ব্যবহারযোগ্য কমান্ডসমূহ:</b>\n"
      "• /start — মূল মেনু চালু করুন\n"
      "• /help — কমান্ড ও ব্যবহার নির্দেশিকা দেখুন\n"
      "• /status — বটের বর্তমান অবস্থা যাচাই করুন\n"
      "• /feedback — মতামত বা রিকোয়েস্ট জমা দিন\n"
      "• /cancel — চলমান প্রক্রিয়া বাতিল করুন"
  )
  await update.message.reply_text(text, parse_mode=ParseMode.HTML)


async def status_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
  await update.message.reply_text(
      "<b>সিস্টেম স্ট্যাটাস:</b> অনলাইন ও সক্রিয়\n<b>মোড:</b> প্রোডাকশন রেডি",
      parse_mode=ParseMode.HTML,
  )


async def callback_router(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
  query = update.callback_query
  if not query:
    return

  await query.answer()
  data = query.data

  if data == "menu_services":
    text = (
        "<b>আমাদের সেবাসমূহ:</b>\n"
        "• অটোমেটেড নোটিফিকেশন ও কমান্ড হ্যান্ডলিং\n"
        "• কাস্টম ওয়ার্কফ্লো ও এপিআই ইন্টিগ্রেশন\n"
        "• ইউজার সাপোর্ট ও ফিডব্যাক ম্যানেজমেন্ট"
    )
    await query.edit_message_text(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(),
    )
  elif data == "menu_support":
    text = (
        "<b>সাপোর্ট তথ্য:</b>\n"
        "সরাসরি মতামত বা সমস্যা জানাতে /feedback কমান্ড ব্যবহার করুন।"
    )
    await query.edit_message_text(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(),
    )
  elif data == "menu_feedback":
    await query.edit_message_text(
        "অনুগ্রহ করে আপনার মতামত বা বার্তা লিখে পাঠান। বাতিল করতে /cancel লিখুন।"
    )


async def feedback_start(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
  await update.message.reply_text(
      "আপনার মতামত বা বিস্তারিত বার্তা লিখুন। প্রক্রিয়াটি বাতিল করতে /cancel"
      " পাঠান।"
  )
  return WAITING_FEEDBACK


async def feedback_receive(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
  user = update.effective_user
  feedback_text = (
      update.message.text.strip()
      if update.message and update.message.text
      else ""
  )

  if not feedback_text:
    await update.message.reply_text(
        "খালি বার্তা গ্রহণ করা যায়নি। অনুগ্রহ করে আবার লিখুন।"
    )
    return WAITING_FEEDBACK

  logger.info(
      "Feedback received | user_id=%s | username=%s | text=%s",
      user.id if user else "unknown",
      user.username if user and user.username else "none",
      feedback_text,
  )

  await update.message.reply_text(
      "ধন্যবাদ! আপনার মতামত সফলভাবে রেকর্ড করা হয়েছে।",
      reply_markup=main_menu_keyboard(),
  )
  return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
  await update.message.reply_text(
      "বর্তমান প্রক্রিয়া বাতিল করা হয়েছে।",
      reply_markup=main_menu_keyboard(),
  )
  return ConversationHandler.END


async def unknown_text(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
  await update.message.reply_text(
      "এই বার্তাটি স্বয়ংক্রিয়ভাবে প্রসেস করা হয়নি। অনুগ্রহ করে মেনু ব্যবহার করুন"
      " বা /help লিখুন।",
      reply_markup=main_menu_keyboard(),
  )


async def error_handler(
    update: object, context: ContextTypes.DEFAULT_TYPE
) -> None:
  logger.error("Exception while handling an update:", exc_info=context.error)


def main() -> None:
  if not BOT_TOKEN or BOT_TOKEN == "আপনার_বট_টোকেন_এখানে_দিন":
    raise RuntimeError(
        "BOT_TOKEN সেট করা নেই। কোডের ভেতর BOT_TOKEN-এ সঠিক টোকেন বসান।"
    )

  app = ApplicationBuilder().token(BOT_TOKEN).build()

  feedback_conv = ConversationHandler(
      entry_points=[CommandHandler("feedback", feedback_start)],
      states={
          WAITING_FEEDBACK: [
              MessageHandler(filters.TEXT & ~filters.COMMAND, feedback_receive)
          ]
      },
      fallbacks=[CommandHandler("cancel", cancel)],
  )

  app.add_handler(CommandHandler("start", start))
  app.add_handler(CommandHandler("help", help_command))
  app.add_handler(CommandHandler("status", status_command))
  app.add_handler(feedback_conv)
  app.add_handler(CallbackQueryHandler(callback_router))
  app.add_handler(
      MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_text)
  )
  app.add_error_handler(error_handler)

  logger.info("Bot started successfully.")
  app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
  main()
