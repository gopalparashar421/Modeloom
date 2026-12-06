"""Single app-wide command host — one registry, shared extras/hooks (Plan 008)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from modeloom.application.commands.catalog import build_default_registry
from modeloom.application.commands.registry import CommandContext, CommandRegistry
from modeloom.application.studio_session import StudioSession
from modeloom.domain.commands import CommandTarget


@dataclass
class CommandHost:
    """Owns the sole ``CommandRegistry`` and Studio UI refresh callback."""

    registry: CommandRegistry = field(default_factory=build_default_registry)
    extras: dict[str, Any] = field(default_factory=dict)
    _session: StudioSession | None = None
    _on_ui: Callable[[], None] | None = None

    @property
    def session(self) -> StudioSession | None:
        return self._session

    def set_session(self, session: StudioSession | None) -> None:
        self._session = session

    def set_ui_callback(self, callback: Callable[[], None] | None) -> None:
        """Called after menubar/shortcut commands that mutate Studio state."""
        self._on_ui = callback

    def context(
        self,
        target: CommandTarget = CommandTarget.GLOBAL,
        *,
        extra_overrides: dict[str, Any] | None = None,
    ) -> CommandContext:
        extras = dict(self.extras)
        if extra_overrides:
            extras.update(extra_overrides)
        return CommandContext(target=target, session=self._session, extras=extras)

    def execute(
        self,
        command_id: str,
        *,
        target: CommandTarget = CommandTarget.GLOBAL,
        extra_overrides: dict[str, Any] | None = None,
        refresh_ui: bool = True,
    ) -> None:
        self.registry.execute(
            command_id,
            self.context(target, extra_overrides=extra_overrides),
        )
        if refresh_ui and self._on_ui is not None:
            self._on_ui()

    def notify_ui(self) -> None:
        if self._on_ui is not None:
            self._on_ui()
