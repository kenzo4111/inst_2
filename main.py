import os
import telebot
import instaloader
from tempfile import NamedTemporaryFile

# Telegram bot tokeningizni shu yerga qo'ying
TOKEN = "7359713313:AAGbK1Bj_k1dRt259fRkUM0fn4g_Gau79_8"
bot = telebot.TeleBot(TOKEN)

# Instaloader obyektini yaratish
L = instaloader.Instaloader(download_comments=False, save_metadata=False, post_metadata_txt_pattern='')

# /start komandasi
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Salom! Instagram video linkini yuboring, men uni video sifatida qaytaraman.")

# Faqat matn xabarlarini qabul qilish
@bot.message_handler(content_types=['text'])
def handle_text(message):
    url = message.text.strip()
    
    if "instagram.com" not in url:
        bot.reply_to(message, "Iltimos, faqat Instagram post linkini yuboring.")
        return

    bot.reply_to(message, "Video yuklanmoqda, kuting...")

    try:
        # Postni olish
        post = instaloader.Post.from_shortcode(L.context, url.split("/")[-2])

        if post.is_video:
            # Video uchun vaqtinchalik fayl
            with NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
                L.download_post(post, target="temp")
                # Instagram video faylini topish
                for file in os.listdir("temp"):
                    if file.endswith(".mp4"):
                        tmp_file_path = os.path.join("temp", file)
                        break
                else:
                    bot.reply_to(message, "Video topilmadi.")
                    return

                # Telegramga video yuborish
                with open(tmp_file_path, "rb") as video:
                    bot.send_video(message.chat.id, video)

            # Vaqtinchalik fayllarni o'chirish
            for file in os.listdir("temp"):
                os.remove(os.path.join("temp", file))
            os.rmdir("temp")
        else:
            bot.reply_to(message, "Bu post video emas.")
    except Exception as e:
        bot.reply_to(message, f"Xatolik yuz berdi: {e}")

# Botni ishlatish
bot.polling(non_stop=True)
