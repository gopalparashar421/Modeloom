"""Application routes — seven platform pages."""

from __future__ import annotations

from enum import StrEnum


class AppRoute(StrEnum):
    HOME = "/home"
    STUDIO = "/studio"
    DATASETS = "/datasets"
    EXPERIMENTS = "/experiments"
    REGISTRY = "/registry"
    DEPLOYMENTS = "/deployments"
    SETTINGS = "/settings"


ROUTE_LABELS: dict[AppRoute, str] = {
    AppRoute.HOME: "Home",
    AppRoute.STUDIO: "Studio",
    AppRoute.DATASETS: "Datasets",
    AppRoute.EXPERIMENTS: "Experiments",
    AppRoute.REGISTRY: "Registry",
    AppRoute.DEPLOYMENTS: "Deployments",
    AppRoute.SETTINGS: "Settings",
}
