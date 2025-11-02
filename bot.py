import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from deep_translator import GoogleTranslator # Импорт для переводчика
import random # Для выбора случайного слова

# Включите логирование, чтобы видеть, что происходит
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram.ext").setLevel(logging.WARNING)


logger = logging.getLogger(__name__) # Исправлено: добавлено два нижних подчеркивания

# --- Ваш токен бота ---
# ЗАМЕНИТЕ 'YOUR_BOT_TOKEN' НА ВАШ РЕАЛЬНЫЙ ТОКЕН, ПОЛУЧЕННЫЙ ОТ @BotFather
TOKEN = "7401296972:AAGZVRW-4mwb8ebIOHfL0KOvPeXPksQBnzU" # <--- ВСТАВЬТЕ ВАШ ТОКЕН СЮДА (внутри кавычек!)

# Определяем состояния для ConversationHandler
CHOOSING, GUESSING_WORD = range(2)

# Список слов для "Слова дня" (Русский: Английский)
WORDS_OF_THE_DAY = {
    "Привет": "Hello",
    "Мир": "World",
    "Собака": "Dog",
    "Кошка": "Cat",
    "Дом": "House",
    "Книга": "Book",
    "Вода": "Water",
    "Солнце": "Sun",
    "Луна": "Moon",
    "Звезда": "Star",
    "Цветок": "Flower",
    "Дерево": "Tree",
    "Время": "Time",
    "Любовь": "Love",
    "Друг": "Friend",
    "Учитель": "Teacher",
    "Школа": "School",
    "Проект": "Project",
    "Компьютер": "Computer",
    "Программирование": "Programming"
}


# Обработчик команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет приветственное сообщение при команде /start."""
    user = update.effective_user
    if user: # Check if user is not None
        await update.message.reply_html(
            f"Привет, {user.mention_html()}! Я простой эхо-бот. Отправь мне что-нибудь!",
        )
    else:
         await update.message.reply_text("Привет! Я простой эхо-бот. Отправь мне что-нибудь!")


# Обработчик текстовых сообщений (эхо)
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет обратно полученное текстовое сообщение."""
    if update.message and update.message.text: # Check if message and text are not None
        await update.message.reply_text(update.message.text)

# Обработчик команды /translate - НОВАЯ ФУНКЦИЯ
async def translate_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Переводит текст, переданный после команды /translate."""
    if not context.args:
        await update.message.reply_text("Пожалуйста, укажите текст для перевода. Например: /translate Привет мир")
        return

    text_to_translate = " ".join(context.args)
    try:
        # Инициализируем переводчик (с русского на английский)
        # Вы можете изменить source='ru' и target='en' на другие языки
        translator = GoogleTranslator(source='ru', target='en', timeout=10) # Увеличиваем таймаут до 10 секунд
        translated_text = translator.translate(text_to_translate)
        await update.message.reply_text(f"Перевод: {translated_text}")
    except Exception as e:
        await update.message.reply_text(f"Произошла ошибка при переводе: {e}")

# Обработчик команды /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет сообщение со списком доступных команд."""
    help_text = (
        "Привет! Я твой Языковой Помощник. Вот что я умею:\n\n"
        "/start - Начать общение со мной\n"
        "/help - Показать список команд\n"
        "/translate [текст] - Перевести текст с русского на английский (например: /translate Привет мир)\n"
        "/word - Получить 'Слово дня' (случайное слово из списка)\n"
        "/exercises - Начать упражнения на угадывание слов\n"
        # Здесь будут добавлены другие команды, когда мы их реализуем
    )
    await update.message.reply_text(help_text)

# Обработчик команды /word
async def word_of_the_day(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет случайное слово из списка с его переводом."""
    if not WORDS_OF_THE_DAY:
        await update.message.reply_text("Список слов для 'Слова дня' пуст!")
        return

    russian_word = random.choice(list(WORDS_OF_THE_DAY.keys()))
    english_translation = WORDS_OF_THE_DAY[russian_word]

    await update.message.reply_text(f"Слово дня:\nРусский: {russian_word}\nАнглийский: {english_translation}")

# Обработчик команды /exercises
async def start_exercises(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Запускает режим упражнений."""
    await update.message.reply_text(
        "Добро пожаловать в раздел упражнений!\n"
        "Я буду давать вам русские слова, а вы должны угадать их английский перевод.\n"
        "Чтобы начать, отправьте /guess_word."
        "Чтобы выйти из упражнений, отправьте /cancel."
    )
    return CHOOSING # Переходим в состояние CHOOSING

# Обработчик команды /cancel (выход из упражнений)
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отменяет текущее упражнение и возвращает бота в обычный режим."""
    await update.message.reply_text("Вы вышли из режима упражнений. Возвращаюсь в обычный режим.")
    return ConversationHandler.END # Завершаем ConversationHandler

# Обработчик команды /guess_word (запуск игры "Угадай слово")
async def start_guessing_word(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начинает игру "Угадай перевод слова"."""
    if not WORDS_OF_THE_DAY:
        await update.message.reply_text("Список слов для игры пуст! Не могу начать игру.")
        return ConversationHandler.END # Выходим из упражнений

    # Выбираем случайное русское слово для угадывания
    russian_word = random.choice(list(WORDS_OF_THE_DAY.keys()))
    context.user_data['current_word_ru'] = russian_word # Сохраняем слово для текущего пользователя
    context.user_data['current_word_en'] = WORDS_OF_THE_DAY[russian_word] # Сохраняем правильный ответ

    await update.message.reply_text(f"Я загадал русское слово: Ⓑ{russian_word}Ⓑ\nКак оно переводится на английский?", parse_mode="Markdown")
    return GUESSING_WORD # Переходим в состояние GUESSING_WORD

# Обработчик текстовых сообщений в состоянии GUESSING_WORD
async def check_guess(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Проверяет ответ пользователя в игре "Угадай слово"."""
    user_guess = update.message.text.strip().lower() # Получаем ответ пользователя, удаляем пробелы и переводим в нижний регистр
    correct_word_ru = context.user_data.get('current_word_ru') # Получаем загаданное русское слово
    correct_word_en = context.user_data.get('current_word_en') # Получаем правильный английский перевод

    if not correct_word_en: # Если вдруг нет загаданного слова (ошибка)
        await update.message.reply_text("Что-то пошло не так. Пожалуйста, попробуйте начать игру заново командой /guess_word.")
        return GUESSING_WORD # Остаемся в этом же состоянии

    if user_guess == correct_word_en.lower(): # Сравниваем ответ пользователя с правильным (тоже в нижнем регистре)
        await update.message.reply_text(
            f"🎉 Отлично! Вы угадали! Правильный перевод слова '{correct_word_ru}' - '{correct_word_en}'.\n"
            "Хотите еще слово? Отправьте /guess_word. Чтобы выйти, отправьте /cancel."
        )
        # Очищаем данные о текущем слове
        del context.user_data['current_word_ru']
        del context.user_data['current_word_en']
        return CHOOSING # Возвращаемся в состояние выбора упражнения
    else:
            await update.message.reply_text(
                f"😔 Неверно. Попробуйте еще раз или отправьте /skip, чтобы узнать правильный ответ.\n"
                f"Или /cancel, чтобы выйти из игры."
            )
            return GUESSING_WORD # Остаемся в состоянии GUESSING_WORD, чтобы пользователь мог попробовать еще раз

# Обработчик команды /skip в состоянии GUESSING_WORD
async def skip_word(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Позволяет пропустить текущее слово в игре."""
    correct_word_ru = context.user_data.get('current_word_ru')
    correct_word_en = context.user_data.get('current_word_en')

    if correct_word_ru and correct_word_en:
        await update.message.reply_text(
            f"Вы пропустили слово '{correct_word_ru}'. Правильный перевод: '{correct_word_en}'.\n"
            "Хотите еще слово? Отправьте /guess_word. Чтобы выйти, отправьте /cancel."
        )
        del context.user_data['current_word_ru']
        del context.user_data['current_word_en']
    else:
        await update.message.reply_text("Нет активного слова для пропуска. Отправьте /guess_word, чтобы начать игру.")

    return CHOOSING # Возвращаемся в состояние выбора упражнения


def main() -> None:
    """Запускает бота."""
    # Создаем объект Application и передаем токен вашего бота
    application = Application.builder().token(TOKEN).build()
    application.initialize() # <-- ДОБАВЛЕНА НОВАЯ СТРОКА

    # Регистрируем обработчики команд и сообщений
    application.add_handler(CommandHandler("start", start))

    # Регистрируем ConversationHandler для режима упражнений
    exercise_handler = ConversationHandler(
        entry_points=[CommandHandler("exercises", start_exercises)],
        states={
            CHOOSING: [
                CommandHandler("guess_word", start_guessing_word),
                # Другие упражнения будут здесь
            ],
            GUESSING_WORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, check_guess),
                CommandHandler("skip", skip_word),
                # Добавляем обработчик для /cancel прямо здесь, если пользователь решит отменить игру
                CommandHandler("cancel", cancel), # <-- ДОБАВЛЕНА РЕГИСТРАЦИЯ КОМАНДЫ /cancel в состоянии GUESSING_WORD
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    application.add_handler(exercise_handler) # <-- ДОБАВЛЕНА РЕГИСТРАЦИЯ ConversationHandler

    # Регистрируем остальные обработчики, которые должны работать вне ConversationHandler
    application.add_handler(CommandHandler("translate", translate_text))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("word", word_of_the_day))
    # Эхо-обработчик должен быть после ConversationHandler, чтобы не перехватывать сообщения внутри него
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))


    # Запускаем бота
    logger.info("Бот запущен. Нажмите Ctrl+C для остановки.")
    # Use run_polling for local execution.
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__": # Исправлено: добавлено два нижних подчеркивания
    main()