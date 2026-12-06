"""Command registry — single source for enablement + execute (ADR-009)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from modeloom.application.studio_session import StudioSession
from modeloom.domain.commands import CommandDef, CommandTarget


@dataclass
class CommandContext:
    target: CommandTarget
    session: StudioSession | None = None
    extras: dict[str, Any] = field(default_factory=dict)


Enablement = Callable[[CommandContext], tuple[bool, str | None]]
Executor = Callable[[CommandContext], None]


@dataclass(frozen=True)
class MenuEntry:
    command_id: str
    label: str
    enabled: bool
    reason: str | None = None
    shortcut: str | None = None


@dataclass
class RegisteredCommand:
    definition: CommandDef
    execute: Executor
    enabled: Enablement


def normalize_shortcut(shortcut: str) -> str:
    s = shortcut.replace(" ", "").lower()
    return s.replace("control", "ctrl").replace("cmd", "meta").replace("command", "meta")


class CommandRegistry:
    """Registers CommandDef + enablement + execute; builds menus and shortcuts."""

    def __init__(self) -> None:
        self._commands: dict[str, RegisteredCommand] = {}
        self._order: list[str] = []

    def register(
        self,
        definition: CommandDef,
        *,
        execute: Executor,
        enabled: Enablement | None = None,
    ) -> None:
        if definition.id in self._commands:
            raise ValueError(f"command already registered: {definition.id}")
        self._commands[definition.id] = RegisteredCommand(
            definition=definition,
            execute=execute,
            enabled=enabled or (lambda _ctx: (True, None)),
        )
        self._order.append(definition.id)

    def get(self, command_id: str) -> RegisteredCommand:
        try:
            return self._commands[command_id]
        except KeyError as exc:
            raise KeyError(f"unknown command: {command_id}") from exc

    def ids(self) -> list[str]:
        return list(self._order)

    def menu_entries(self, ctx: CommandContext) -> list[MenuEntry]:
        entries: list[MenuEntry] = []
        for cid in self._order:
            cmd = self._commands[cid]
            if ctx.target not in cmd.definition.target_kinds:
                continue
            ok, reason = cmd.enabled(ctx)
            entries.append(
                MenuEntry(
                    command_id=cid,
                    label=cmd.definition.label,
                    enabled=ok,
                    reason=reason,
                    shortcut=cmd.definition.shortcut,
                )
            )
        return entries

    def execute(self, command_id: str, ctx: CommandContext) -> None:
        cmd = self.get(command_id)
        ok, reason = cmd.enabled(ctx)
        if not ok:
            raise RuntimeError(reason or f"command disabled: {command_id}")
        cmd.execute(ctx)

    def dispatch_shortcut(self, shortcut: str, ctx: CommandContext) -> bool:
        want = normalize_shortcut(shortcut)
        for cid in self._order:
            cmd = self._commands[cid]
            sc = cmd.definition.shortcut
            if sc is None or normalize_shortcut(sc) != want:
                continue
            ok, _reason = cmd.enabled(ctx)
            if not ok:
                return False
            cmd.execute(ctx)
            return True
        return False
