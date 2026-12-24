import math

from highrise import BaseBot
from highrise import __main__
from highrise.__main__ import BotDefinition
from highrise.models import AnchorPosition, CurrencyItem, Item, Position, Reaction, SessionMetadata, User
from src.handlers.handleEvents import handle_chat, handle_join, handle_leave, handle_start, handle_whisper, handle_emote, handle_tips, handle_reactions, handle_movements
from src.handlers.handleCommands import CommandHandler
from asyncio import run as arun
from config.config import authorization
from src.database import test_connection
from src.private_messages import PrivateMessages
from src.code_worker import CodeWorker
from src.proximity import Proximity
from src.idle import IdleDance


class Bot(BaseBot):
    def __init__(self):
        self.command_handler = CommandHandler(self)
        self.private_messages = PrivateMessages(self)
        self.code_worker = CodeWorker(self)
        self.proximity = Proximity(self)
        self.idle_dance = IdleDance(self)
        self.bot_user_id = None
        super().__init__()

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        self.bot_user_id = session_metadata.user_id
        await handle_start(self, session_metadata)
        await self.proximity.sync()
        await test_connection()
        # self.code_worker.start()
        self.idle_dance.start()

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

        if user_id == self.bot_user_id:
            return

        await self.private_messages.handle(
            user_id,
            conversation_id
        )

    async def on_user_join(self, user: User, pos: Position) -> None:
        self.proximity.update(user, pos)
        await handle_join(self, user)

    async def on_user_leave(self, user: User) -> None:
        self.proximity.remove(user.id)
        await handle_leave(self, user)

    async def on_emote(self, user: User, emote_id: str, receiver: User | None) -> None:
        await handle_emote(self, user, emote_id, receiver)

    async def on_tip(self, sender: User, receiver: User, tip: CurrencyItem | Item) -> None:
        await handle_tips(self, sender, receiver, tip)

    async def on_reaction(self, user: User, reaction: Reaction, receiver: User) -> None:
        await handle_reactions(self, user, reaction, receiver)

    async def on_user_move(
        self, user: User,
        destination: Position | AnchorPosition
    ) -> None:

        previous = self.proximity.positions.get(user.id)

        self.proximity.update(user, destination)

        if (
            user.id != self.bot_user_id
            and previous
            and isinstance(previous[1], Position)
            and isinstance(destination, Position)
        ):
            old = previous[1]

            distance = math.dist(
                (old.x, old.y, old.z),
                (destination.x, destination.y, destination.z)
            )

            if distance >= 15.0 or abs(destination.y - old.y) >= 6.0:
                try:
                    await self.highrise.teleport(
                        user.id, destination
                    )
                except Exception as e:
                    print(f"[TELEPORT] Erro: {e}")

        await handle_movements(self, user, destination)

    async def run(self, room_id, token):
        definitions = [BotDefinition(self, room_id, token)]
        await __main__.main(definitions)


if __name__ == "__main__":
    room_id = authorization.room
    token = authorization.token
    arun(Bot().run(room_id, token))
