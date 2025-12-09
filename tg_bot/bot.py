import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)


TOKEN = "8051778201:AAFV_fR8j1Kcgz_IcVfc_hDpu3zNROs-GOs" 

OPENWEATHER_API_KEY = "3268cc6ca47d5f2e046bcb50ddf5e1c0"
WEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"



# --- 1. Обработчик команды /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обрабатывает команду /start"""
    if update.message:
        await update.message.reply_text(
            'Привет! 👋 Я погодный бот. Отправь мне название города, и я пришлю тебе прогноз!'
        )

# --- 2. Обработчик погоды 
async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        
        return 
        
    city = update.message.text
    
    # Параметры запроса
    params = {
        'q': city,
        'appid': OPENWEATHER_API_KEY, # Ваш ключ
        'units': 'metric', # Температура в Цельсиях
        'lang': 'ru'       # Ответ на русском
    }

    try:
        response = requests.get(WEATHER_URL, params=params)
        data = response.json()

        if response.status_code == 200:
            
            # --- ЛОГИКА ПАРСИНГА ДАННЫХ ИЗ JSON ---
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            description = data['weather'][0]['description']
            city_name = data['name']
            
            # Создание форматированного сообщения
            message = (
                f"**Погода в городе {city_name.upper()}** 🌤️:\n"
                f"* Температура: **{temp:.1f}°C**\n"
                f"* Ощущается как: {feels_like:.1f}°C\n"
                f"* Описание: **{description.capitalize()}**"
            )
            
            # Отправка ответа с форматированием Markdown
            if update.message:
                await update.message.reply_text(message, parse_mode='Markdown')
            
        elif response.status_code == 404 and update.message:
            await update.message.reply_text(f"Город **'{city}'** не найден. Проверьте правильность написания.")
        else:
            # Выводим ошибку в лог, если она не 404
            logger.error(f"Ошибка API OpenWeatherMap: {data.get('message', 'Неизвестная ошибка')}")
            if update.message:
                await update.message.reply_text("Произошла ошибка при запросе к погодному API.")

    except requests.exceptions.RequestException:
        if update.message:
            await update.message.reply_text("Ошибка соединения с внешним API.")

# --- 3. Основная функция запуска бота ---
def main() -> None:
    
    # 1. Создание Application
    application = Application.builder().token(TOKEN).build()

    application = (
        Application.builder()
        .token(TOKEN)
        .base_request(timeout=30.0) # Увеличиваем таймаут до 30 секунд
        .build()
    )
    
    # 2. Регистрация обработчиков
    application.add_handler(CommandHandler("start", start))
    # Обрабатывает текстовые сообщения, которые НЕ являются командами
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, weather))

    # 3. Запуск бота (Polling)
    logger.info("Бот запущен...")
    application.run_polling(poll_interval=3)

if __name__ == "__main__":
    main()