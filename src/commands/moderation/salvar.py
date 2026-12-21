import asyncio
import base64
import json
import math
import os
import urllib.request
from pathlib import Path
from highrise.models import User


OWNER_ID = "634dc0002878f7dc55944959"

REPOSITORY = "yalexandre647-creator/highrise-funcionapfv"
BRANCH = "master"
FILE_PATH = "config/json/emotes.json"

API_URL = (
    f"https://api.github.com/repos/"
    f"{REPOSITORY}/contents/{FILE_PATH}"
)


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "salvar"
        self.description = "Salvar tempos e desativacoes dos emotes"
        self.cooldown = 0
        self.saving = False

    def github_request(self, method, token, data=None):
        body = None

        if data is not None:
            body = json.dumps(data).encode("utf-8")

        request = urllib.request.Request(
            API_URL,
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "Highrise-Emote-Save",
                "X-GitHub-Api-Version": "2022-11-28"
            }
        )

        if method == "GET":
            request.full_url += f"?ref={BRANCH}"

        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            return json.loads(response.read())

    def save_github(self, token, original, updated):
        remote = self.github_request("GET", token)

        remote_emotes = json.loads(
            base64.b64decode(remote["content"])
        )

        if remote_emotes == updated:
            return

        if remote_emotes != original:
            raise RuntimeError(
                "O arquivo do GitHub mudou. "
                "Salvamento cancelado para evitar sobrescrita."
            )

        content = json.dumps(
            updated,
            ensure_ascii=False,
            indent=2
        ) + "\n"

        encoded = base64.b64encode(
            content.encode("utf-8")
        ).decode("ascii")

        self.github_request(
            "PUT",
            token,
            {
                "message": "Atualizar emotes pelo bot [skip render]",
                "content": encoded,
                "sha": remote["sha"],
                "branch": BRANCH
            }
        )

    async def execute(self, user: User, args: list, message: str):
        if user.id != OWNER_ID:
            return

        if self.saving:
            await self.bot.highrise.send_whisper(
                user.id,
                "Já existe um salvamento em andamento."
            )
            return

        token = os.environ.get("GITHUB_TOKEN")

        if not token:
            await self.bot.highrise.send_whisper(
                user.id,
                "GITHUB_TOKEN não configurado."
            )
            return

        adjustments = {
            key: value
            for key, value in self.bot.emote_adjustments.items()
            if value != 0
        }

        pending = dict(
            getattr(self.bot, "emote_disabled_pending", {})
        )

        if not adjustments and not pending:
            await self.bot.highrise.send_whisper(
                user.id,
                "Nenhuma alteração para salvar."
            )
            return

        self.saving = True

        try:
            path = Path(FILE_PATH)

            original = json.loads(
                path.read_text(encoding="utf-8")
            )

            updated = json.loads(json.dumps(original))

            durations = {}
            disabled_ids = set()

            for emote in updated:
                emote_id = emote["id"]

                # Salvar ajustes de tempo
                if emote_id in adjustments:
                    duration = float(emote["duration"])
                    adjustment = adjustments[emote_id]

                    new_duration = round(
                        duration + adjustment, 6
                    )

                    if (
                        not math.isfinite(new_duration)
                        or new_duration < 0.5
                    ):
                        raise ValueError(
                            f"Tempo inválido: {emote_id}"
                        )

                    emote["duration"] = new_duration
                    durations[emote_id] = new_duration

                # Salvar desativacoes
                if emote_id in pending:
                    emote["disabled"] = True
                    disabled_ids.add(emote_id)

            if set(durations) != set(adjustments):
                raise ValueError(
                    "Existem ajustes de emotes ausentes na lista."
                )

            if disabled_ids != set(pending):
                raise ValueError(
                    "Existem emotes selecionados ausentes na lista."
                )

            total = sum(
                1 for emote in updated
                if not emote.get("disabled", False)
            )

            if total == 0:
                raise ValueError(
                    "Não é possível desativar todos os emotes."
                )

            await self.bot.highrise.send_whisper(
                user.id,
                f"💾 Salvando alterações no GitHub..."
            )

            await asyncio.to_thread(
                self.save_github,
                token,
                original,
                updated
            )

            temp_path = path.with_suffix(".tmp")

            temp_path.write_text(
                json.dumps(
                    updated,
                    ensure_ascii=False,
                    indent=2
                ) + "\n",
                encoding="utf-8"
            )

            os.replace(temp_path, path)

            emote_command = (
                self.bot.command_handler.commands.get("emote")
            )

            if emote_command:
                emote_command.load_emotes()

                for player_id, emote_data in list(
                    emote_command.active_emotes.items()
                ):
                    emote_id, duration = emote_data

                    if emote_id in durations:
                        emote_command.active_emotes[player_id] = (
                            emote_id,
                            durations[emote_id]
                        )

            # Limpar ajustes salvos
            for emote_id, adjustment in adjustments.items():
                current = self.bot.emote_adjustments.get(
                    emote_id, 0.0
                )

                remaining = round(
                    current - adjustment, 6
                )

                if remaining == 0:
                    self.bot.emote_adjustments.pop(
                        emote_id, None
                    )
                else:
                    self.bot.emote_adjustments[emote_id] = remaining

            # Limpar desativacoes salvas
            pending_store = getattr(
                self.bot, "emote_disabled_pending", {}
            )

            for emote_id in disabled_ids:
                pending_store.pop(emote_id, None)

            print(
                f"[SALVAR] {len(durations)} tempos atualizados | "
                f"{len(disabled_ids)} desativados | "
                f"{total} emotes ativos."
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"✅ Alterações salvas no GitHub!\n"
                f"⏱️ Tempos ajustados: {len(durations)}\n"
                f"❌ Desativados: {len(disabled_ids)}\n"
                f"🎭 Emotes disponíveis: {total}"
            )

        except Exception as e:
            print(f"[SALVAR] Erro: {e}")

            await self.bot.highrise.send_whisper(
                user.id,
                "❌ Falha ao concluir o salvamento. Confira os logs."
            )

        finally:
            self.saving = False
