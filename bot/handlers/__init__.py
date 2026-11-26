from aiogram import Router

from . import start, youtube


def get_routers() -> list[Router]:
    return [start.router, youtube.router]