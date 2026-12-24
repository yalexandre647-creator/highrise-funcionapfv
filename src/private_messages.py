import time

from src.colors import ColorSystem, COLOR_MENU
from src.code_admin import CodeAdmin

from src.database import (
    activate_subscriber,
    deactivate_subscriber,
    subscriber_status
)

from src.code_events import (
    get_latest_code,
    get_recent_codes
)


class PrivateMessages:

    def __init__(self, bot):
        self.bot = bot
        self.last_menu = {}
        self.processing = set()
        self.admin = CodeAdmin(bot)
        self.colors = ColorSystem()

    async def send(self, conversation_id, message):

        await self.bot.highrise.send_message(
            conversation_id,
            message
        )

    async def handle(self, user_id, conversation_id):

        if user_id in self.processing:
            return

        self.processing.add(user_id)

        try:

            conversation = await self.bot.highrise.get_messages(
                conversation_id
            )

            if not conversation.messages:
                return

            message = conversation.messages[0].content

            if not message:
                return

            command = message.strip().lower()

            # Sistema de cores
            responses = self.colors.handle(
                user_id, message
            )

            if responses is not None:

                for response in responses:
                    await self.send(
                        conversation_id,
                        response
                    )

                return

            # Sistema administrativo
            if await self.admin.handle(
                user_id,
                conversation_id,
                message
            ):
                return

            if command == "/ativar":

                await activate_subscriber(
                    user_id,
                    conversation_id
                )

                await self.send(
                    conversation_id,
                    "<#90EE90><b>✅ Inscrição ativada!\n\n"
                    "<#FFFFFF>Você receberá novos códigos "
                    "diretamente aqui no privado.\n\n"
                    "Para cancelar, envie <#FFD700>/desativar."
                )

            elif command == "/desativar":

                await deactivate_subscriber(user_id)

                await self.send(
                    conversation_id,
                    "<#FF9999><b>🔕 Notificações desativadas.\n\n"
                    "<#FFFFFF>Para voltar a receber códigos, "
                    "envie <#FFD700>/ativar."
                )

            elif command == "/status":

                active = await subscriber_status(user_id)

                if active:

                    await self.send(
                        conversation_id,
                        "<#90EE90><b>🟢 Sua inscrição está ativa!\n\n"
                        "<#FFFFFF>Você receberá os próximos códigos."
                    )

                else:

                    await self.send(
                        conversation_id,
                        "<#FF9999><b>🔴 Sua inscrição está inativa.\n\n"
                        "<#FFFFFF>Envie <#FFD700>/ativar "
                        "<#FFFFFF>para participar."
                    )

            elif command == "/codigo":

                latest = await get_latest_code()

                if latest:

                    await self.send(
                        conversation_id,
                        "<#DDA0DD><b>🎁 ÚLTIMO CÓDIGO DIVULGADO\n\n"
                        f"<#FFD700><b>{latest['code']}\n\n"
                        "<#FFFFFF>Resgate antes que expire!"
                    )

                else:

                    await self.send(
                        conversation_id,
                        "<#DDA0DD>📭 Nenhum código disponível no momento."
                    )

            elif command == "/codigos":

                codes = await get_recent_codes(5)

                if codes:

                    lines = [
                        f"<#FFFFFF>{i}. <#FFD700>{item['code']}"
                        for i, item in enumerate(codes, 1)
                    ]

                    await self.send(
                        conversation_id,
                        "<#DDA0DD><b>🎁 ÚLTIMOS CÓDIGOS DIVULGADOS\n\n"
                        + "\n".join(lines)
                        + "\n\n<#FFFFFF>Alguns códigos podem ter expirado."
                    )

                else:

                    await self.send(
                        conversation_id,
                        "<#DDA0DD>📭 Nenhum código disponível no momento."
                    )

            else:

                now = time.monotonic()

                self.last_menu = {
                    uid: timestamp
                    for uid, timestamp in self.last_menu.items()
                    if now - timestamp < 30
                }

                last = self.last_menu.get(user_id)

                if last is not None and now - last < 30:
                    return

                for menu in COLOR_MENU:
                    await self.send(
                        conversation_id,
                        menu
                    )

                self.last_menu[user_id] = now

        except Exception as e:

            print(
                f"[PRIVATE] Erro: {e}",
                flush=True
            )

            try:

                await self.send(
                    conversation_id,
                    "<#FF9999><b>⚠️ Serviço temporariamente indisponível.\n\n"
                    "<#FFFFFF>Tente novamente mais tarde."
                )

            except Exception:
                pass

        finally:

            self.processing.discard(user_id)
