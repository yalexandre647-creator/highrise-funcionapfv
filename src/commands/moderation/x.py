from highrise.models import User


OWNER_ID = "634dc0002878f7dc55944959"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "x"
        self.description = "Marcar emotes para desativação"
        self.cooldown = 0

        if not hasattr(self.bot, "emote_disabled_pending"):
            self.bot.emote_disabled_pending = {}

    async def execute(self, user: User, args: list, message: str):
        if user.id != OWNER_ID:
            return

        pending = self.bot.emote_disabled_pending

        salvar = self.bot.command_handler.commands.get("salvar")

        if salvar and salvar.saving:
            await self.bot.highrise.send_whisper(
                user.id, "Aguarde o salvamento terminar."
            )
            return

        if not args:
            if not pending:
                await self.bot.highrise.send_whisper(
                    user.id, "Nenhum emote marcado."
                )
                return

            for number, name in pending.values():
                await self.bot.highrise.send_whisper(
                    user.id, f"❌ {number} - {name}"
                )

            return

        action = args[0].lower()

        if action == "cancelar":
            pending.clear()

            await self.bot.highrise.send_whisper(
                user.id, "Todas as seleções foram canceladas."
            )
            return

        if action == "voltar":
            if not pending:
                await self.bot.highrise.send_whisper(
                    user.id, "Nenhuma seleção para desfazer."
                )
                return

            _, (number, name) = pending.popitem()

            await self.bot.highrise.send_whisper(
                user.id, f"↩️ {number} - {name} restaurado."
            )
            return

        if not action.isdecimal():
            await self.bot.highrise.send_whisper(
                user.id, "Use: /x 17"
            )
            return

        emote_command = (
            self.bot.command_handler.commands.get("emote")
        )

        if not emote_command:
            return

        emote = emote_command.find_emote(action)

        if not emote:
            await self.bot.highrise.send_whisper(
                user.id, "Emote não encontrado."
            )
            return

        emote_id = emote["id"]
        number = int(action)
        name = emote["name"]

        if emote_id in pending:
            await self.bot.highrise.send_whisper(
                user.id, "Esse emote já está marcado."
            )
            return

        pending[emote_id] = (number, name)

        await self.bot.highrise.send_whisper(
            user.id,
            f"❌ {number} - {name} marcado.\n"
            f"Pendentes: {len(pending)}\n"
            f"Use /salvar para confirmar."
        )
