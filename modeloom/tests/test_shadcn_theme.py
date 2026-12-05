"""Shadcn Theme host (Plan 011 Phase B)."""

from __future__ import annotations

import flet as ft
import flet_shadcn_ui as shad
from flet.controls.types import Brightness

from modeloom.presentation.shadcn_theme import wrap_app_chrome


def test_wrap_app_chrome_defaults_to_non_expanding_slate_dark() -> None:
    inner = ft.Text("x")
    themed = wrap_app_chrome(inner)
    assert isinstance(themed, shad.Theme)
    assert themed.color_scheme is shad.ColorScheme.SLATE
    assert themed.brightness is Brightness.DARK
    assert themed.expand is False
    assert themed.content is inner


def test_wrap_app_chrome_expand_opt_in() -> None:
    themed = wrap_app_chrome(ft.Text("x"), expand=True)
    assert themed.expand is True


def test_shell_module_does_not_wrap_page_tree_in_theme() -> None:
    """Regression: ShadTheme in the shell Column/Row broke Studio layout."""
    import inspect

    from modeloom.presentation import shell as shell_mod

    src = inspect.getsource(shell_mod.build_shell)
    assert "wrap_app_chrome" not in src
    assert "page.add" in src


def test_shell_uses_navigation_drawer_not_rail() -> None:
    import inspect

    from modeloom.presentation import shell as shell_mod

    src = inspect.getsource(shell_mod.build_shell)
    assert "NavigationDrawer" in src
    assert "page.drawer" in src
    assert "show_drawer" in src
    assert "close_drawer" in src


def test_studio_inspector_is_right_sheet_with_toolbar_trigger() -> None:
    import inspect

    from modeloom.presentation.studio import page as studio_page

    src = inspect.getsource(studio_page.build_studio_page)
    assert "SheetSide.RIGHT" in src
    assert "Inspector" in src
    assert "ButtonVariant.PRIMARY" in src
    assert "show_dialog" in src
    assert "pop_dialog" in src


def test_build_menubar_from_stubs_has_five_top_items() -> None:
    from modeloom.presentation.menu_stubs import MENU_STUBS
    from modeloom.presentation.shadcn_menus import build_menubar

    bar = build_menubar(MENU_STUBS)
    # ft.MenuBar overlays submenus; shad.Menubar laid them in-flow (half-page gap).
    assert isinstance(bar, ft.MenuBar)
    assert len(bar.controls) == 5
    labels = [
        c.content.value if isinstance(c.content, ft.Text) else c.content for c in bar.controls
    ]
    assert labels == ["File", "Edit", "View", "Run", "Help"]
    for item in bar.controls:
        assert isinstance(item, ft.SubmenuButton)
        assert item.controls
        for child in item.controls:
            assert child.disabled is True


def test_canvas_viewport_root_clips_and_expands() -> None:
    """Composition A must clip + expand so edges cannot paint over the library."""
    from modeloom.application.studio_session import StudioSession
    from modeloom.domain.graph import GraphDocument
    from modeloom.presentation.studio.canvas_viewport import CanvasViewport

    session = StudioSession(project_id="p", graph=GraphDocument(id="g", name="g"))
    vp = CanvasViewport(session)
    assert vp.root.expand is True
    assert vp.root.clip_behavior == ft.ClipBehavior.HARD_EDGE
    # Viewer expands inside the clipped slot; Studio page sizes the canvas so
    # WORLD_W does not overflow the library sibling (inspector is a Sheet).
    assert vp._viewer.expand is True
    assert vp._world.width == 2400.0
    assert vp._world.height == 1600.0
