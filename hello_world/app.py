import os
import boto3
import telegram
import json
import re
import asyncio

try:
    TOKEN = os.environ["BOT_TOKEN"]
except KeyError:
    raise RuntimeError("TOKEN not set")


BOT = telegram.Bot(token=TOKEN)
PAGER_TRIGGER = ["/bananaphone", "/page"]
USERNAME_REGEX = re.compile(r"@[a-zA-Z_]+")
CONNECT_CLIENT = boto3.client("connect")

phonebook = {
    "@fangyiiiii": os.environ["MY_PHONE_NUMBER"],
}


async def send_page(user: str, msg: telegram.Message) -> None:
    phone_number = phonebook.get(user)
    if not phone_number:
        await msg.reply_text(f"I don't have the phone number of {user}")
        return
    await msg.reply_text(f"Sending a page to {user}")
    CONNECT_CLIENT.start_outbound_voice_contact(
        ContactFlowId="f8a9c7b7-a15f-4002-a429-6c13d76161ae",
        InstanceId="483ec786-45ff-471f-8803-e744ccfa28fa",
        QueueId="a692e859-ae4b-4431-a59e-21c2db2c2623",
        DestinationPhoneNumber=phone_number,
    )


async def async_handler(event, context):
    body = json.loads(event["body"])
    update = telegram.Update.de_json(body, BOT)
    if not update or not update.message or not update.message.text:
        return {}
    search_space = update.message.text.lower()
    if not (search_space and any(trigger in search_space for trigger in PAGER_TRIGGER)):
        return {}
    user = USERNAME_REGEX.search(search_space)
    if user:
        actual_user = user[0]
        await send_page(actual_user, update.message)
    else:
        await update.message.reply_text("Not sure who you want me to page")
    return {}


def lambda_handler(event, context):
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(async_handler(event, context))
