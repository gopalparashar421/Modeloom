"""Platform pages — Home, Datasets, Registry, Deployments, Settings (Plan 006)."""

from modeloom.presentation.pages.datasets import build_datasets_page
from modeloom.presentation.pages.deployments import build_deployments_page
from modeloom.presentation.pages.home import build_home_page
from modeloom.presentation.pages.registry import build_registry_page
from modeloom.presentation.pages.settings import build_settings_page

__all__ = [
    "build_datasets_page",
    "build_deployments_page",
    "build_home_page",
    "build_registry_page",
    "build_settings_page",
]
