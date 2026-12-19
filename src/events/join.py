from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")

    await bot.highrise.chat(
        f"""{user.username} 👋 <#DDA0DD><b>Opa! Seja muito bem-vindo(a) ao Café Público! 💜
🤖 <#FFFFFF>Quer conversar comigo? Use <#FFD700>!<#FFFFFF> antes da pergunta.
💃 <#FFFFFF>Temos <#DDA0DD>282 emotes<#FFFFFF>! Use o número (1 a 282) ou o nome.
🛑 <#FF5555>Digite STOP para parar seu emote.
☕ <#FFD700>Divirta-se e aproveite a estadia!"""
    )
