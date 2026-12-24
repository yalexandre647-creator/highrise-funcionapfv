import colorsys
import random
import re
import time
import unicodedata


COLOR_MENU = (
    (
        "<#60A5FA><b>🎨 COLOR STUDIO | ENGLISH</b>\n\n"
        "<#FFFFFF>Create custom colors for your bio, "
        "posts and room names!\n\n"
        "<#60A5FA><b>HOW TO USE</b>\n"
        "<#FFFFFF>• Send a color name: blue, pink, red.\n"
        "• Send random for a random color.\n"
        "• Send colors to view the color list.\n"
        "• Send colors 2 to view the next page.\n\n"
        "<#60A5FA><b>CUSTOMIZE YOUR COLOR</b>\n"
        "<#FFFFFF>+ Darker | - Lighter\n"
        "+6 Darker by 6 steps\n"
        "-6 Lighter by 6 steps\n\n"
        "You can also send a HEX code, like #50C878.\n\n"
        "You will receive the HEX code and a colored "
        "example in separate messages. Copy the HEX code "
        "and use it in your custom text!\n\n"
        "Your selected color is remembered for 1 hour "
        "after your last adjustment.\n\n"
        "<#60A5FA>Created by @XD_Yago"
    ),
    (
        "<#60A5FA><b>🎨 COLOR STUDIO | PORTUGUÊS</b>\n\n"
        "<#FFFFFF>Crie cores personalizadas para sua bio, "
        "publicações e nomes de salas!\n\n"
        "<#60A5FA><b>COMO USAR</b>\n"
        "<#FFFFFF>• Digite uma cor: azul, rosa, vermelho.\n"
        "• Digite aleatoria para uma cor aleatória.\n"
        "• Digite cores para consultar a lista.\n"
        "• Digite cores 2 para a próxima página.\n\n"
        "<#60A5FA><b>PERSONALIZE SUA COR</b>\n"
        "<#FFFFFF>+ Escurecer | - Clarear\n"
        "+6 Escurecer 6 níveis\n"
        "-6 Clarear 6 níveis\n\n"
        "Você também pode enviar um código HEX, "
        "como #50C878.\n\n"
        "Você receberá o código HEX e um exemplo "
        "colorido em mensagens separadas. Copie o código "
        "para personalizar seus textos!\n\n"
        "Sua cor fica salva por 1 hora após o último ajuste.\n\n"
        "<#60A5FA>Criado por @XD_Yago"
    )
)


COLORS = dict(item.split(":") for item in """
aliceblue:F0F8FF antiquewhite:FAEBD7 aqua:00FFFF
aquamarine:7FFFD4 azure:F0FFFF beige:F5F5DC
bisque:FFE4C4 black:000000 blanchedalmond:FFEBCD
blue:0000FF blueviolet:8A2BE2 brown:A52A2A
burlywood:DEB887 cadetblue:5F9EA0 chartreuse:7FFF00
chocolate:D2691E coral:FF7F50 cornflowerblue:6495ED
cornsilk:FFF8DC crimson:DC143C cyan:00FFFF
darkblue:00008B darkcyan:008B8B darkgoldenrod:B8860B
darkgray:A9A9A9 darkgrey:A9A9A9 darkgreen:006400
darkkhaki:BDB76B darkmagenta:8B008B darkolivegreen:556B2F
darkorange:FF8C00 darkorchid:9932CC darkred:8B0000
darksalmon:E9967A darkseagreen:8FBC8F darkslateblue:483D8B
darkslategray:2F4F4F darkslategrey:2F4F4F darkturquoise:00CED1
darkviolet:9400D3 deeppink:FF1493 deepskyblue:00BFFF
dimgray:696969 dimgrey:696969 dodgerblue:1E90FF
firebrick:B22222 floralwhite:FFFAF0 forestgreen:228B22
fuchsia:FF00FF gainsboro:DCDCDC ghostwhite:F8F8FF
gold:FFD700 goldenrod:DAA520 gray:808080 grey:808080
green:008000 greenyellow:ADFF2F honeydew:F0FFF0
hotpink:FF69B4 indianred:CD5C5C indigo:4B0082
ivory:FFFFF0 khaki:F0E68C lavender:E6E6FA
lavenderblush:FFF0F5 lawngreen:7CFC00 lemonchiffon:FFFACD
lightblue:ADD8E6 lightcoral:F08080 lightcyan:E0FFFF
lightgoldenrodyellow:FAFAD2 lightgray:D3D3D3
lightgrey:D3D3D3 lightgreen:90EE90 lightpink:FFB6C1
lightsalmon:FFA07A lightseagreen:20B2AA lightskyblue:87CEFA
lightslategray:778899 lightslategrey:778899 lightsteelblue:B0C4DE
lightyellow:FFFFE0 lime:00FF00 limegreen:32CD32
linen:FAF0E6 magenta:FF00FF maroon:800000
mediumaquamarine:66CDAA mediumblue:0000CD mediumorchid:BA55D3
mediumpurple:9370DB mediumseagreen:3CB371 mediumslateblue:7B68EE
mediumspringgreen:00FA9A mediumturquoise:48D1CC mediumvioletred:C71585
midnightblue:191970 mintcream:F5FFFA mistyrose:FFE4E1
moccasin:FFE4B5 navajowhite:FFDEAD navy:000080
oldlace:FDF5E6 olive:808000 olivedrab:6B8E23
orange:FFA500 orangered:FF4500 orchid:DA70D6
palegoldenrod:EEE8AA palegreen:98FB98 paleturquoise:AFEEEE
palevioletred:DB7093 papayawhip:FFEFD5 peachpuff:FFDAB9
peru:CD853F pink:FFC0CB plum:DDA0DD powderblue:B0E0E6
purple:800080 rebeccapurple:663399 red:FF0000
rosybrown:BC8F8F royalblue:4169E1 saddlebrown:8B4513
salmon:FA8072 sandybrown:F4A460 seagreen:2E8B57
seashell:FFF5EE sienna:A0522D silver:C0C0C0
skyblue:87CEEB slateblue:6A5ACD slategray:708090
slategrey:708090 snow:FFFAFA springgreen:00FF7F
steelblue:4682B4 tan:D2B48C teal:008080
thistle:D8BFD8 tomato:FF6347 turquoise:40E0D0
violet:EE82EE wheat:F5DEB3 white:FFFFFF
whitesmoke:F5F5F5 yellow:FFFF00 yellowgreen:9ACD32
emerald:50C878
""".split())


PORTUGUESE = {
    "azul": "blue",
    "azul claro": "lightblue",
    "azul escuro": "darkblue",
    "azul royal": "royalblue",
    "azul marinho": "navy",
    "azul celeste": "skyblue",
    "verde": "green",
    "verde claro": "lightgreen",
    "verde escuro": "darkgreen",
    "verde limão": "lime",
    "verde esmeralda": "emerald",
    "esmeralda": "emerald",
    "verde oliva": "olive",
    "vermelho": "red",
    "vermelho escuro": "darkred",
    "rosa": "pink",
    "rosa claro": "lightpink",
    "rosa choque": "hotpink",
    "roxo": "purple",
    "violeta": "violet",
    "lilás": "thistle",
    "lavanda": "lavender",
    "amarelo": "yellow",
    "amarelo claro": "lightyellow",
    "laranja": "orange",
    "laranja escuro": "darkorange",
    "preto": "black",
    "branco": "white",
    "cinza": "gray",
    "cinza claro": "lightgray",
    "cinza escuro": "darkgray",
    "marrom": "brown",
    "dourado": "gold",
    "ouro": "gold",
    "prata": "silver",
    "turquesa": "turquoise",
    "ciano": "cyan",
    "magenta": "magenta",
    "bege": "beige",
    "coral": "coral",
    "salmão": "salmon",
    "vinho": "maroon",
    "marfim": "ivory",
    "menta": "mintcream",
    "pêssego": "peachpuff"
}


def normalize(text):
    text = unicodedata.normalize(
        "NFKD", text.lower()
    )

    return "".join(
        char for char in text
        if char.isascii() and char.isalnum()
    )


PT_NAMES = {
    normalize(name): color
    for name, color in PORTUGUESE.items()
}


class ColorSystem:

    def __init__(self):
        self.sessions = {}
        self.memory_duration = 3600
        self.adjustment = 0.05
        self.next_cleanup = 0

    def cleanup(self, now):

        if now < self.next_cleanup:
            return

        self.sessions = {
            uid: data
            for uid, data in self.sessions.items()
            if now - data[4] < self.memory_duration
        }

        self.next_cleanup = now + 60

    def format_color(self, h, l, s, language):

        r, g, b = colorsys.hls_to_rgb(h, l, s)

        hex_color = (
            f"#{round(r * 255):02X}"
            f"{round(g * 255):02X}"
            f"{round(b * 255):02X}"
        )

        example = (
            "EXEMPLO" if language == "pt"
            else "EXAMPLE"
        )

        return [
            hex_color,
            f"<{hex_color}><b>{example}"
        ]

    def handle(self, user_id, message):

        raw = message.strip()

        if not raw or raw.startswith("/"):
            return None

        now = time.monotonic()
        self.cleanup(now)

        parts = raw.split(maxsplit=1)
        command = parts[0].lower()

        previous = self.sessions.get(user_id)

        if previous and (
            now - previous[4] >= self.memory_duration
        ):
            self.sessions.pop(user_id, None)
            previous = None

        language = previous[3] if previous else "en"

        limit_notice = None

        if command in ("colors", "cores"):

            portuguese = command == "cores"

            names = sorted(
                PORTUGUESE if portuguese else COLORS
            )

            try:
                page = int(parts[1]) if len(parts) > 1 else 1
            except ValueError:
                page = 1

            size = 10
            total = (len(names) + size - 1) // size

            page = max(1, min(page, total))
            start = (page - 1) * size

            selected = names[start:start + size]

            response = (
                f"🎨 {page}/{total}\n"
                + ", ".join(selected)
            )

            if page < total:
                response += f"\n{command} {page + 1}"

            return [response]

        adjustment_match = re.fullmatch(
            r"([+-])([0-9]*)", raw
        )

        if adjustment_match:

            if previous is None:
                return [
                    "Choose a color / Escolha uma cor:\n"
                    "blue | azul"
                ]

            h, l, s, language, _ = previous

            direction = adjustment_match.group(1)

            steps = min(
                int(adjustment_match.group(2) or "1"),
                20
            )

            if steps == 0:
                return [
                    "Use +1 ou -1." if language == "pt"
                    else "Use +1 or -1."
                ]

            amount = self.adjustment * steps

            if direction == "+":

                notice = (
                    "⚠️ Você chegou ao tom mais escuro."
                    if language == "pt"
                    else "⚠️ You reached the darkest shade."
                )

                if l <= 0.000001:
                    return [notice]

                l = max(0.0, round(l - amount, 6))

                if l == 0.0:
                    limit_notice = notice

            else:

                notice = (
                    "⚠️ Você chegou ao tom mais claro."
                    if language == "pt"
                    else "⚠️ You reached the lightest shade."
                )

                if l >= 0.999999:
                    return [notice]

                l = min(1.0, round(l + amount, 6))

                if l == 1.0:
                    limit_notice = notice

        else:

            name = normalize(raw)

            if name in (
                "random", "aleatoria", "aleatorio"
            ):

                language = (
                    "en" if name == "random" else "pt"
                )

                value = f"{random.randrange(16777216):06X}"

            elif re.fullmatch(
                r"#[0-9a-fA-F]{6}", raw
            ):

                value = raw[1:].upper()

            elif name in PT_NAMES:

                language = "pt"
                value = COLORS[PT_NAMES[name]]

            elif name in COLORS:

                language = "en"
                value = COLORS[name]

            else:
                return None

            r = int(value[0:2], 16) / 255
            g = int(value[2:4], 16) / 255
            b = int(value[4:6], 16) / 255

            h, l, s = colorsys.rgb_to_hls(r, g, b)

        self.sessions[user_id] = (
            h, l, s, language, now
        )

        responses = self.format_color(
            h, l, s, language
        )

        if limit_notice:
            responses.append(limit_notice)

        return responses
