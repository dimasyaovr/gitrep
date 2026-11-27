from aiogram import Router

from . import admin, start, youtube


def get_routers() -> list[Router]:
    return [admin.router, start.router, youtube.router]
