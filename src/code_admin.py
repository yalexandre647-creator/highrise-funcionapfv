from src.database import get_active_subscribers


OWNER_ID = "634dc0002878f7dc55944959"


class CodeAdmin:

    def __init__(self, bot):
        self.bot = bot

    async def handle(self, user_id, conversation_id, message):

        command = message.strip().lower()

        if command not in (
            "/inscritos",
            "/codigoteste"
        ):
            return False

        if user_id != OWNER_ID:

            await self.bot.highrise.send_message(
                conversation_id,
                "<#FF9999><b>⛔ Comando restrito."
            )

            return True

        if command == "/inscritos":

            subscribers = await get_active_subscribers()

            total = len(subscribers)

            await self.bot.highrise.send_message(
                conversation_id,
                "<#DDA0DD><b>📊 CENTRAL DE CÓDIGOS\n\n"
                "<#FFFFFF>Inscritos ativos: "
                f"<#FFD700><b>{total}\n\n"
                "<#90EE90>🟢 Consulta realizada com sucesso!"
            )

        elif command == "/codigoteste":

            await self.bot.highrise.send_message(
                conversation_id,
                "<#DDA0DD><b>🎁 NOVO CÓDIGO HIGHRISE\n\n"
                "<#FFFFFF>Código de resgate:\n\n"
                "<#FFD700><b>TESTE2026\n\n"
                "<#FFFFFF>Resgate antes que expire!\n\n"
                "<#90EE90>🧪 Notificação de teste."
            )

        return True
