import asyncio

from src.database import (
    get_active_subscribers,
    subscriber_status
)

from src.code_events import (
    get_next_event,
    mark_event_processing,
    mark_event_sent
)

from src.code_deliveries import (
    create_deliveries,
    get_pending_deliveries,
    mark_delivery_sent,
    mark_delivery_error,
    mark_delivery_skipped
)


class CodeWorker:

    def __init__(self, bot):
        self.bot = bot
        self.task = None

    def start(self):

        if self.task and not self.task.done():
            return

        self.task = asyncio.create_task(self.run())

        print(
            "[CODES] Distribuidor iniciado.",
            flush=True
        )

    async def run(self):

        while True:

            try:

                event = await get_next_event()

                if event:

                    await self.process_event(event)

                else:

                    await asyncio.sleep(15)

            except asyncio.CancelledError:
                raise

            except Exception as e:

                print(
                    f"[CODES] Erro: {e}",
                    flush=True
                )

                await asyncio.sleep(30)

    async def process_event(self, event):

        event_id = event["id"]
        code = event["code"]

        print(
            f"[CODES] Processando evento {event_id}",
            flush=True
        )

        if event["status"] == "pending":

            subscribers = await get_active_subscribers()

            await create_deliveries(
                event_id,
                subscribers
            )

            await mark_event_processing(event_id)

        message = (
            "<#DDA0DD><b>🎁 NOVO CÓDIGO HIGHRISE\n\n"
            "<#FFFFFF>Código de resgate:\n\n"
            f"<#FFD700><b>{code}\n\n"
            "<#FFFFFF>Resgate antes que expire!\n\n"
            "<#DDA0DD>Para cancelar, envie /desativar."
        )

        while True:

            deliveries = await get_pending_deliveries(
                event_id
            )

            if not deliveries:
                break

            for delivery in deliveries:

                delivery_id = delivery["id"]

                active = await subscriber_status(
                    delivery["user_id"]
                )

                if not active:

                    await mark_delivery_skipped(
                        delivery_id
                    )

                    continue

                try:

                    await self.bot.highrise.send_message(
                        delivery["conversation_id"],
                        message
                    )

                except asyncio.CancelledError:
                    raise

                except Exception as e:

                    await mark_delivery_error(
                        delivery_id,
                        delivery["attempts"],
                        e
                    )

                    print(
                        f"[CODES] Falha na entrega {delivery_id}: {e}",
                        flush=True
                    )

                    await asyncio.sleep(5)

                    continue

                await mark_delivery_sent(delivery_id)

                await asyncio.sleep(1)

        await mark_event_sent(event_id)

        print(
            f"[CODES] Evento {event_id} finalizado.",
            flush=True
        )
