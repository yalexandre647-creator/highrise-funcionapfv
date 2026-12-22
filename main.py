from highrise import BaseBot
from highrise import __main__
from highrise.__main__ import BotDefinition
from highrise.models import AnchorPosition, CurrencyItem, Item, Position, Reaction, SessionMetadata, User
from src.handlers.handleEvents import handle_chat, handle_join, handle_leave, handle_start, handle_whisper, handle_emote, handle_tips, handle_reactions, handle_movements
from src.handlers.handleCommands import CommandHandler
from asyncio import run as arun
from config.config import authorization
from src.database import test_connection
import asyncio


class Bot(BaseBot):
    def __init__(self):
        self.command_handler = CommandHandler(self)
        self.dm_test_task = None
        super().__init__()

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        await handle_start(self, session_metadata)
        await test_connection()

    async def on_chat(self, user: User, message: str) -> None:
        await handle_chat(self, user, message)

    async def on_whisper(self, user: User, message: str) -> None:
        await handle_whisper(self, user, message)

    async def on_message(
        self,
        user_id: str,
        conversation_id: str,
        is_new_conversation: bool
    ) -> None:

        if user_id != "634dc0002878f7dc55944959":
            return

        try:
            conversation = await self.highrise.get_messages(
                conversation_id
            )

            if not conversation.messages:
                return

            message = conversation.messages[0].content

            if not message or message.strip().lower() != "/teste":
                return

            if self.dm_test_task and not self.dm_test_task.done():
                return

            await self.highrise.send_message(
                conversation_id,
                "Teste iniciado! Saia da sala. Enviarei outra mensagem em 30 segundos."
            )

            self.dm_test_task = asyncio.create_task(
                self.test_private_message(conversation_id)
            )

            print("[DM] Teste iniciado.", flush=True)

        except Exception as e:
            print(f"[DM] Erro: {e}", flush=True)

    async def test_private_message(self, conversation_id: str) -> None:
        try:
            await asyncio.sleep(30)

            await self.highrise.send_message(
                conversation_id,
                "Teste concluido! Se voce estiver fora da sala, nosso sistema de mensagens privadas funcionou!"
            )

            print("[DM] Mensagem enviada com sucesso.", flush=True)

        except Exception as e:
            print(f"[DM] Falha no envio: {e}", flush=True)

    async def on_user_join(self, user: User, pos: Position) -> None:
        await handle_join(self, user)

    async def on_user_leave(self, user: User) -> None:
        await handle_leave(self, user)

    async def on_emote(self, user: User, emote_id: str, receiver: User | None) -> None:
        await handle_emote(self, user, emote_id, receiver)

    async def on_tip(self, sender: User, receiver: User, tip: CurrencyItem | Item) -> None:
        await handle_tips(self, sender, receiver, tip)

    async def on_reaction(self, user: User, reaction: Reaction, receiver: User) -> None:
        await handle_reactions(self, user, reaction, receiver)

    async def on_user_move(self, user: User, destination: Position | AnchorPosition) -> None:
        await handle_movements(self, user, destination)

    async def run(self, room_id, token):
        definitions = [BotDefinition(self, room_id, token)]
        await __main__.main(definitions)


if __name__ == "__main__":
    room_id = authorization.room
    token = authorization.token
    arun(Bot().run(room_id, token))
