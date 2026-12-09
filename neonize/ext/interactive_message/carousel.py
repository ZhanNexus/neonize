from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Self

from ...proto.waE2E.WAWebProtobufsE2E_pb2 import ContextInfo, Message
from .base import CustomInteractiveMessage, InteractiveMessageBuilder

if TYPE_CHECKING:
    from ...aioze.client import NewAClient
    from ...client import NewClient


class CarouselMessage(CustomInteractiveMessage, InteractiveMessageBuilder):
    """Fluent builder untuk carousel WhatsApp, strukturnya sama dengan send_carousel."""

    def __init__(self) -> None:
        super().__init__()
        self._cards: list[dict[str, Any]] = []

    # -- Setters -------------------------------------------------------------

    def set_body(self, body: str) -> Self:
        self._body = body
        return self

    def set_footer(self, footer: str) -> Self:
        self._footer = footer
        return self

    def set_context_info(self, context_info: ContextInfo) -> Self:
        self._context_info = context_info
        return self

    # -- Card management -----------------------------------------------------

    def add_card(self, card: dict[str, Any] | Sequence[dict[str, Any]]) -> Self:
        cards = list(card) if isinstance(card, (list, tuple)) else [card]
        self._cards.extend(cards)
        return self

    # -- Helpers -------------------------------------------------------------

    @staticmethod
    def _base_card(data: dict[str, Any]) -> dict[str, Any]:
        return {
            "header": {
                "title": data.get("title", ""),
                "hasMediaAttachment": True,
            },
            "body": {"text": data.get("card_body", "")},
            "footer": {"text": data.get("card_footer", "")},
            "nativeFlowMessage": {"buttons": data.get("buttons", [])},
        }

    def _build_message(self, carousel_cards: list[dict[str, Any]]) -> Message:
        payload = {
            "body": {"text": self._body},
            "footer": {"text": self._footer},
            "carouselMessage": {"cards": carousel_cards, "messageVersion": 1},
        }
        message = Message(interactiveMessage=payload)
        if self._context_info is not None:
            message.interactiveMessage.contextInfo.MergeFrom(self._context_info)
        return message

    # -- CustomInteractiveMessage contract -----------------------------------

    def prepare_send(self, client: NewClient) -> Message:
        """Versi sync. Butuh client sync yang punya build_image_message / build_video_message tanpa await."""
        carousel_cards = []
        for data in self._cards:
            card = self._base_card(data)
            image_url = data.get("image_url", "")
            video_url = data.get("video_url", "")

            if image_url:
                image_message = client.build_image_message(image_url)
                card["header"]["imageMessage"] = image_message.imageMessage
            elif video_url:
                video_message = client.build_video_message(video_url)
                card["header"]["videoMessage"] = video_message.videoMessage

            carousel_cards.append(card)

        return self._build_message(carousel_cards)

    async def prepare_asend(self, client: NewAClient) -> Message:
        carousel_cards = []
        for data in self._cards:
            card = self._base_card(data)
            image_url = data.get("image_url", "")
            video_url = data.get("video_url", "")

            if image_url:
                image_message = await client.build_image_message(image_url)
                card["header"]["imageMessage"] = image_message.imageMessage
            elif video_url:
                video_message = await client.build_video_message(video_url)
                card["header"]["videoMessage"] = video_message.videoMessage

            carousel_cards.append(card)

        return self._build_message(carousel_cards)
