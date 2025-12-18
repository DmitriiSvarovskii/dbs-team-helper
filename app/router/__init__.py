from aiogram import Router

from .anti_system_messages import router as anti_system_messages_router


router = Router(name=__name__)

router.include_routers(
    anti_system_messages_router,
)
