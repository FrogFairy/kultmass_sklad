import telebot
import sqlite3
from datetime import datetime
from telebot import types
import const

bot = telebot.TeleBot(const.TOKEN)
conn = sqlite3.connect('warehouse.db')

CATEGORIES = ['канцелярия', 'костюм', 'мерч', 'реквизит', 'расходник', 'материал']

class ItemData:
    def __init__(self):
        self.name = None
        self.quantity = 1
        self.unit_of_measure = None
        self.purchase_date = None
        self.event = None
        self.category = None
        self.box_number = None
        self.taken_date = None

user_states = {}

# При запуске бота (?)
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()

    button_add = types.InlineKeyboardButton(text='➕ Добавить вещь',
                                            callback_data='add_item')
    button_all = types.InlineKeyboardButton(text='📦 Все вещи',
                                            callback_data='show_all')
    button_search = types.InlineKeyboardButton(text='🔍 Поиск',
                                            callback_data='search_item')
    button_categories = types.InlineKeyboardButton(text='📊 По категориям',
                                            callback_data='show_categories')
    button_box = types.InlineKeyboardButton(text='📦 По номеру коробки',
                                            callback_data='box_number')
    button_take = types.InlineKeyboardButton(text='✏️ Взять со склада',
                                            callback_data='take_item')
    
    markup.add(button_add, button_all)
    markup.add(button_search, button_take)
    markup.add(button_categories, button_box)
    bot.send_message(
        message.chat.id,
        '👋 Добро пожаловать в КультмAss.Склад!\n'
        'Выберите действие:',
        reply_markup=markup
    )

# Обработчик текстовых сообщений
# @bot.message_handler(func=lambda message: True)
# def handle_text(message):
#     text = message.text
    
#     if text == '➕ Добавить вещь':
#         add_item_start(message)
    
#     elif text == '📦 Все вещи':
#         show_all_items(message)
    
#     elif text == '🔍 Поиск':
#         search_item_start(message)
    
#     elif text == '📊 По категориям':
#         show_categories(message)
    
#     elif text == '✏️ Взять со склада':
#         take_item_start(message)
    
#     elif text == '📦 По номеру коробки':
#         search_by_box_start(message)

# ==================== ДОБАВЛЕНИЕ ВЕЩИ ====================
@bot.callback_query_handler(func=lambda call: call.data == 'add_item')
def add_item_start(call):
    message = call.message
    chat_id = message.chat.id
    message_id = message.message_id
    user_states[message.chat.id] = {'action': 'add_item', 'data': ItemData()}
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text='Введите название вещи:'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].name is None)
def add_item_name(message):
    user_states[message.chat.id]['data'].name = message.text
    bot.send_message(
        message.chat.id,
        'Введите количество (по умолчанию 1):'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].name is None and
                     user_states[message.chat.id]['data'].quantity == 1)
def add_item_name(message):
    try:
        quantity = int(message.text)
        user_states[message.chat.id]['data'].quantity = quantity
    except:
        user_states[message.chat.id]['data'].quantity = 1
    bot.send_message(
        message.chat.id,
        'Введите единицы измерения (шт., рулоны и т.д.):'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].unit_of_measure is None)
def add_item_quantity(message):
    user_states[message.chat.id]['data'].unit_of_measure = message.text
    
    bot.send_message(
        message.chat.id,
        'Введите дату закупки (в формате ДД-ММ-ГГГГ) или "пропустить":'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].purchase_date is None)
def add_item_purchase_date(message):
    if message.text.lower() != 'пропустить':
        try:
            date = datetime.strptime(message.text, '%d-%m-%Y')
            user_states[message.chat.id]['data'].purchase_date = date
            bot.send_message(
                message.chat.id,
                'Введите название мероприятия:'
            )
        except:
            bot.send_message(message.chat.id, 'Неверный формат даты.' \
            ' Используйте формат ДД-ММ-ГГГГ или отправьте "пропустить"')
    else:
        date = datetime.date.today()
        user_states[message.chat.id]['data'].purchase_date = date
        bot.send_message(
            message.chat.id,
            f'Установлена дата {date}.' \
            ' Введите название мероприятия:'
        )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].event is None)
def add_item_event(message):
    user_states[message.chat.id]['data'].event = message.text
    
    markup = types.InlineKeyboardMarkup()

    button_add = types.InlineKeyboardButton(text='➕ Добавить вещь',
                                            callback_data='add_item')
    button_all = types.InlineKeyboardButton(text='📦 Все вещи',
                                            callback_data='show_all')
    button_search = types.InlineKeyboardButton(text='🔍 Поиск',
                                            callback_data='search_item')
    button_categories = types.InlineKeyboardButton(text='📊 По категориям',
                                            callback_data='show_categories')
    button_box = types.InlineKeyboardButton(text='📦 По номеру коробки',
                                            callback_data='box_number')
    button_take = types.InlineKeyboardButton(text='✏️ Взять со склада',
                                            callback_data='take_item')
    for cat in CATEGORIES:
        markup.add(cat)
    markup.add('❌ Отмена')
    
    bot.send_message(
        message.chat.id,
        'Выберите категорию:',
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].category is None)
def add_item_category(message):
    if message.text in CATEGORIES:
        user_states[message.chat.id]['data'].category = message.text
        bot.send_message(
            message.chat.id,
            'Введите номер коробки:',
            reply_markup=types.ReplyKeyboardRemove()
        )
    elif message.text == '❌ Отмена':
        del user_states[message.chat.id]
        bot.send_message(
            message.chat.id,
            'Добавление отменено.',
            reply_markup=get_main_keyboard()
        )
    else:
        bot.send_message(message.chat.id, 'Пожалуйста, выберите категорию из списка.')

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'add_item' and
                     user_states[message.chat.id]['data'].category is not None and
                     user_states[message.chat.id]['data'].box_number is None)
def add_item_box(message):
    data = user_states[message.chat.id]['data']
    data.box_number = message.text
    
    # Сохраняем в БД
    conn = sqlite3.connect('warehouse.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO items (name, quantity, purchase_date, event, category, box_number, taken_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (data.name, data.quantity, data.purchase_date, data.event, data.category, data.box_number, None))
    conn.commit()
    conn.close()
    
    del user_states[message.chat.id]
    bot.send_message(
        message.chat.id,
        f'✅ Вещь "{data.name}" успешно добавлена на склад!',
        reply_markup=get_main_keyboard()
    )

# ==================== ПРОСМОТР ВСЕХ ВЕЩЕЙ ====================
def show_all_items(message):
    conn = sqlite3.connect('warehouse.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM items ORDER BY id DESC')
    items = cursor.fetchall()
    conn.close()
    
    if not items:
        bot.send_message(message.chat.id, '📭 Склад пуст')
        return
    
    response = '📦 Все вещи на складе:\n\n'
    for item in items:
        status = '❌ Взято' if item[7] else '✅ На складе'
        response += f"ID: {item[0]}\n"
        response += f"Название: {item[1]}\n"
        response += f"Количество: {item[2]}\n"
        if item[3]:
            response += f"Дата закупки: {item[3]}\n"
        if item[4]:
            response += f"Мероприятие: {item[4]}\n"
        response += f"Категория: {item[5]}\n"
        response += f"Коробка №: {item[6]}\n"
        response += f"Статус: {status}\n"
        if item[7]:
            response += f"Взято: {item[7]}\n"
        response += '-' * 20 + '\n'
    
    # Разбиваем длинные сообщения
    if len(response) > 4096:
        for x in range(0, len(response), 4096):
            bot.send_message(message.chat.id, response[x:x+4096])
    else:
        bot.send_message(message.chat.id, response)

# ==================== ПОИСК ====================
def search_item_start(message):
    user_states[message.chat.id] = {'action': 'search'}
    bot.send_message(
        message.chat.id,
        'Введите название вещи для поиска:'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'search')
def search_item(message):
    search_term = message.text
    conn = sqlite3.connect('warehouse.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM items WHERE name LIKE ? ORDER BY id DESC', (f'%{search_term}%',))
    items = cursor.fetchall()
    conn.close()
    
    if not items:
        bot.send_message(message.chat.id, f'❌ Ничего не найдено по запросу "{search_term}"')
    else:
        response = f'🔍 Результаты поиска по "{search_term}":\n\n'
        for item in items:
            status = '❌ Взято' if item[7] else '✅ На складе'
            response += f"ID: {item[0]} | {item[1]} (Кол-во: {item[2]}) | Категория: {item[5]} | Коробка №{item[6]} | {status}\n"
        
        bot.send_message(message.chat.id, response)
    
    del user_states[message.chat.id]

# ==================== ПО КАТЕГОРИЯМ ====================
def show_categories(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for cat in CATEGORIES:
        markup.add(cat)
    markup.add('❌ Отмена')
    
    user_states[message.chat.id] = {'action': 'category_select'}
    bot.send_message(
        message.chat.id,
        'Выберите категорию:',
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'category_select')
def show_category_items(message):
    if message.text in CATEGORIES:
        conn = sqlite3.connect('warehouse.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM items WHERE category = ? ORDER BY id DESC', (message.text,))
        items = cursor.fetchall()
        conn.close()
        
        if not items:
            bot.send_message(message.chat.id, f'📭 В категории "{message.text}" ничего нет')
        else:
            response = f'📊 Категория: {message.text}\n\n'
            for item in items:
                status = '❌ Взято' if item[7] else '✅ На складе'
                response += f"ID: {item[0]} | {item[1]} (Кол-во: {item[2]}) | Коробка №{item[6]} | {status}\n"
            
            bot.send_message(message.chat.id, response)
        
        del user_states[message.chat.id]
        bot.send_message(message.chat.id, 'Выберите действие:', reply_markup=get_main_keyboard())
    
    elif message.text == '❌ Отмена':
        del user_states[message.chat.id]
        bot.send_message(message.chat.id, 'Отменено', reply_markup=get_main_keyboard())

# ==================== ВЗЯТЬ СО СКЛАДА ====================
def take_item_start(message):
    user_states[message.chat.id] = {'action': 'take_item'}
    bot.send_message(
        message.chat.id,
        'Введите ID вещи, которую берете со склада:'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'take_item')
def take_item(message):
    try:
        item_id = int(message.text)
        
        conn = sqlite3.connect('warehouse.db')
        cursor = conn.cursor()
        
        # Проверяем, есть ли такая вещь и не взята ли она уже
        cursor.execute('SELECT name, taken_date FROM items WHERE id = ?', (item_id,))
        item = cursor.fetchone()
        
        if not item:
            bot.send_message(message.chat.id, '❌ Вещь с таким ID не найдена')
        elif item[1] is not None:
            bot.send_message(message.chat.id, f'❌ Вещь "{item[0]}" уже взята со склада')
        else:
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute('UPDATE items SET taken_date = ? WHERE id = ?', (today, item_id))
            conn.commit()
            bot.send_message(message.chat.id, f'✅ Вещь "{item[0]}" отмечена как взятая {today}')
        
        conn.close()
    except ValueError:
        bot.send_message(message.chat.id, '❌ Пожалуйста, введите числовой ID')
    
    del user_states[message.chat.id]

# ==================== ПОИСК ПО КОРОБКЕ ====================
def search_by_box_start(message):
    user_states[message.chat.id] = {'action': 'search_box'}
    bot.send_message(
        message.chat.id,
        'Введите номер коробки:'
    )

@bot.message_handler(func=lambda message: 
                     message.chat.id in user_states and 
                     user_states[message.chat.id]['action'] == 'search_box')
def search_by_box(message):
    box_number = message.text
    
    conn = sqlite3.connect('warehouse.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM items WHERE box_number = ? ORDER BY id DESC', (box_number,))
    items = cursor.fetchall()
    conn.close()
    
    if not items:
        bot.send_message(message.chat.id, f'📭 В коробке №{box_number} ничего нет')
    else:
        response = f'📦 Коробка №{box_number}:\n\n'
        for item in items:
            status = '❌ Взято' if item[7] else '✅ На складе'
            response += f"ID: {item[0]} | {item[1]} (Кол-во: {item[2]}) | Категория: {item[5]} | {status}\n"
        
        bot.send_message(message.chat.id, response)
    
    del user_states[message.chat.id]

# Вспомогательная функция для основной клавиатуры
def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('➕ Добавить вещь', '📦 Все вещи')
    markup.add('🔍 Поиск', '📊 По категориям')
    markup.add('✏️ Взять со склада', '📦 По номеру коробки')
    return markup

# Запуск бота
if __name__ == '__main__':
    print('Бот запущен...')
    bot.infinity_polling()