import time

from src.database import (
    activate_subscriber,
    deactivate_subscriber,
    subscriber_status
)


MENU = (
    "🎁 <b>CENTRAL DE CÓDIGOS HIGHRISE\n\n"
    "Receba novos códigos e códigos reativados "
    "diretamente no seu privado, mesmo fora da sala!\n\n"
    "📋 COMANDOS DISPONÍVEIS\n\n"
    "/ativar — Receber notificações.\n"
    "/desativar — Cancelar notificações.\n"
    "/status — Consultar sua inscrição.\n"
    "/ajuda — Exibir este menu.\n\n"
    "💜 Serviço totalmente gratuito!\n\n"
    "⚙️ Sistema criado por @XD_Yago"
)


class PrivateMessages:

    def __init__(self, bot):
        self.bot = bot
        self.last_menu = {}
        self.processing = set()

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

            if command == "/ativar":

                await activate_subscriber(
                    user_id,
                    conversation_id
                )

                await self.send(
                    conversation_id,
                    "✅ <b>Inscrição ativada!\n\n"
                    "Você receberá novos códigos "
                    "diretamente aqui no privado.\n\n"
                    "Para cancelar, envie /desativar."
                )

            elif command == "/desativar":

                await deactivate_subscriber(user_id)

                await self.send(
                    conversation_id,
                    "🔕 <b>Notificações desativadas.\n\n"
                    "Para voltar a receber códigos, "
                    "envie /ativar."
                )

            elif command == "/status":

                active = await subscriber_status(user_id)

                if active:

                    await self.send(
                        conversation_id,
                        "🟢 <b>Sua inscrição está ativa!\n"
                        "Você receberá os próximos códigos."
                    )

                else:

                    await self.send(
                        conversation_id,
                        "🔴 <b>Sua inscrição está inativa.\n"
                        "Envie /ativar para participar."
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

                await self.send(
                    conversation_id,
                    MENU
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
                    "⚠️ <b>Serviço temporariamente indisponível. "
                    "Tente novamente mais tarde."
                )

            except Exception:
                pass

        finally:

            self.processing.discard(user_id)
