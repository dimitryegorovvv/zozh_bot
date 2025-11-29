import asyncio
from database import async_session
from model import Exercises

async def add_in_db():
    async with async_session() as session:
        add_obj = Exercises(
            title='Повороты головы из стороны в сторону',
            description='Присядьте на стул, устойчиво поставьте ноги, стопы полностью на полу. Держите спину прямо, смотрите четко вперед, расправьте плечи и грудь. Руки сложите на колени или поставьте на пояс. Теперь начните делать главное движение: влево поверните голову, доведя подбородок до уровня верхушки плеча, далее верните назад и повторите в правую сторону. Выполняйте плавно, медленно, не опуская голову вниз. Базовое упражнение для мышц шеи сидя на стуле снимает болевые ощущения и зажимы, избавляет от сонливости и уменьшает усталость глаз.',
            url='content/Povoroty_golovy_sidya_na_stule.gif',
            category='neck'
        )
        session.add(add_obj)
        await session.commit()

asyncio.run(add_in_db())