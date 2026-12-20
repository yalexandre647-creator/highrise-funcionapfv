
import os


class config:
    prefix = '/'
    botID = '645bd4f34c387117bbcb8dfb'
    botName = 'XD_bot_'
    ownerName = 'XD_yago'
    roomName = 'Cafe público'

    coordinates = {
        'x': 8.5,
        'y': 0.6000,
        'z': 20.5,
        'facing': 'FrontRight'
    }


class loggers:
    SessionMetadata = True
    messages = True
    whispers = True
    joins = True
    leave = True
    tips = True
    emotes = False
    reactions = False
    userMovement = False


class messages:
    invalidPosition = "Your position could not be determined."
    invalidPlayer = "{user} is not in the room."
    invalidUser = "User {user} is not found."
    invalidUsage = "Usage: {prefix}{commandName}{args}"
    invalidUserFormat = "Invalid user format. Please use '@username'."


class permissions:
    owners = ['XD_yago']
    moderators = ['XD_yago']


class authorization:
    room = os.environ.get("HIGHRISE_ROOM_ID")
    token = os.environ.get("HIGHRISE_BOT_TOKEN")
