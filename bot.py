import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from dotenv import load_dotenv
from database import async_session
from sqlalchemy import select
from model import Exercises, Users
from aiogram.types import FSInputFile, ReplyKeyboardMarkup, KeyboardButton
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import random

load_dotenv()

TOKEN = os.getenv('BOT_TOKEN')

bot = Bot(TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()


async def send_exercises():
    async with async_session() as session:
        result = await session.execute(select(Users))
        users = result.scalars().all()
        exercises = await session.execute(select(Exercises))
        exercises_scalars = exercises.scalars().all()
        for user in users:
            if not user.is_need_stop:
                random_exercise_id = random.randint(1, len(exercises_scalars))
                exercise = await session.execute(select(Exercises).where(Exercises.id == random_exercise_id))
                result = exercise.scalar_one_or_none()
                gif = FSInputFile(result.url)
                await bot.send_message(
                    user.tg_user_id, 
                    result.title
                )
                await bot.send_animation(user.tg_user_id, gif)
                await bot.send_message(
                    user.tg_user_id, 
                    result.description
                )
            

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Следующее')],
        [KeyboardButton(text='Стоп')],
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start(message: types.Message):
    async with async_session() as session:
        user_tg_id = message.from_user.id
        user = await session.execute(select(Users).where(Users.tg_user_id == user_tg_id))
        result = user.scalar_one_or_none()
        result.is_need_stop = False
        await session.commit()
        check_user = select(Users).where(Users.tg_user_id == message.from_user.id)
        result = await session.execute(check_user)
        user = result.scalar_one_or_none()
        if user:
            await message.answer(
                'Для того, чтобы увидеть команды, откройте клавиатуру бота',
                reply_markup=keyboard
            )
        else:
            new_user = Users(tg_user_id=message.from_user.id)
            session.add(new_user)
            await session.commit()
            await message.answer(
                "Вас приветствует бот для поддержания здорового" \
                "образа жизни. Каждый час Вам будет отправляться" \
                "случайное упражнение. Но вы также сможете на клавиатуре" \
                "бота нажать 'следующее' для его немедленного получения",
                reply_markup=keyboard
                )
            

@dp.message(F.text.in_({'Следующее', 'Старт'}) )
async def message_next(message: types.Message):
    async with async_session() as session:
        user_tg_id = message.from_user.id
        user = await session.execute(select(Users).where(Users.tg_user_id == user_tg_id))
        result = user.scalar_one_or_none()
        result.is_need_stop = False
        await session.commit()
        exercises = await session.execute(select(Exercises))
        exercises_scalars = exercises.scalars().all()
        random_exercise_id = random.randint(1, len(exercises_scalars))
        exercise = await session.execute(select(Exercises).where(Exercises.id == random_exercise_id))
        result = exercise.scalar_one_or_none()
        gif = FSInputFile(result.url)
        await session.commit()
        await message.answer(
            result.title,
            reply_markup=keyboard
        )
        await message.answer_animation(gif)
        await message.answer(
            result.description
        )

@dp.message(F.text == 'Стоп')
async def message_next(message: types.Message):
    async with async_session() as session:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text='Старт')],
            ],
            resize_keyboard=True
        )
        user_tg_id = message.from_user.id
        user = await session.execute(select(Users).where(Users.tg_user_id == user_tg_id))
        result = user.scalar_one_or_none()
        result.is_need_stop = True
        await session.commit()
        await message.answer(
            'Теперь бот не будет присылать Вам упражнения ="(',
            reply_markup=keyboard
        )




async def main():
    scheduler.add_job(send_exercises, 'interval', seconds=30)
    scheduler.start()
    await dp.start_polling(bot)
    

if __name__ == "__main__":
    asyncio.run(main())
