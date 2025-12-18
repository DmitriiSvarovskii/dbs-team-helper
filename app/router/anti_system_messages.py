import logging
from aiogram import Router, F
from aiogram.types import Message
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramMigrateToChat,
)

log = logging.getLogger("anti_system_messages")

router = Router(name="anti_system_messages")

SYSTEM_FILTER = (
    F.new_chat_members
    | F.left_chat_member
    | F.new_chat_title
    | F.new_chat_photo
    | F.delete_chat_photo
    | F.group_chat_created
    | F.supergroup_chat_created
    | F.message_auto_delete_timer_changed
    | F.pinned_message
    | F.migrate_from_chat_id
    | F.migrate_to_chat_id
    | F.video_chat_scheduled
    | F.video_chat_started
    | F.video_chat_ended
    | F.video_chat_participants_invited
)


@router.message(F.chat.type.in_({"group", "supergroup"}) & SYSTEM_FILTER)
async def delete_system_messages(message: Message) -> None:
    log.info(
        "SYSTEM_MESSAGE | chat_id=%s chat_type=%s msg_id=%s "
        "migrate_from=%s migrate_to=%s",
        message.chat.id,
        message.chat.type,
        message.message_id,
        message.migrate_from_chat_id,
        message.migrate_to_chat_id,
    )

    try:
        await message.delete()
        log.info(
            "SYSTEM_MESSAGE_DELETED | chat_id=%s msg_id=%s",
            message.chat.id,
            message.message_id,
        )

    except TelegramMigrateToChat as e:
        log.warning(
            "CHAT_MIGRATED | old_chat_id=%s new_chat_id=%s msg_id=%s",
            message.chat.id,
            e.migrate_to_chat_id,
            message.message_id,
        )

        try:
            await message.bot.delete_message(
                chat_id=e.migrate_to_chat_id,
                message_id=message.message_id,
            )
            log.info(
                "SYSTEM_MESSAGE_DELETED_AFTER_MIGRATE | new_chat_id=%s msg_id=%s",
                e.migrate_to_chat_id,
                message.message_id,
            )
        except (TelegramBadRequest, TelegramForbiddenError) as ex:
            log.error(
                "DELETE_FAILED_AFTER_MIGRATE | new_chat_id=%s msg_id=%s error=%s",
                e.migrate_to_chat_id,
                message.message_id,
                ex,
            )

    except TelegramForbiddenError as e:
        log.error(
            "DELETE_FORBIDDEN | chat_id=%s msg_id=%s error=%s",
            message.chat.id,
            message.message_id,
            e,
        )

    except TelegramBadRequest as e:
        log.error(
            "DELETE_BAD_REQUEST | chat_id=%s msg_id=%s error=%s",
            message.chat.id,
            message.message_id,
            e,
        )
