"""Deterministic role-taxonomy loading and competency coverage scoring."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import yaml

Coverage = Literal["none", "weak", "solid"]


@dataclass(frozen=True)
class RoleCompetency:
    key: str
    weight: int


@dataclass(frozen=True)
class Role:
    key: str
    name: str
    competencies: tuple[RoleCompetency, ...]


@dataclass(frozen=True)
class CompetencyCoverage:
    key: str
    weight: int
    coverage: Coverage
    shortfall: float


def load_roles(path: Path) -> tuple[Role, ...]:
    payload: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("version") != 1:
        raise ValueError("role taxonomy must use version 1")
    raw_roles = payload.get("roles")
    if not isinstance(raw_roles, list):
        raise ValueError("role taxonomy must contain a roles list")

    roles: list[Role] = []
    seen_role_keys: set[str] = set()
    for raw_role in raw_roles:
        if not isinstance(raw_role, dict):
            raise ValueError("each role must be a mapping")
        role_key = raw_role.get("key")
        role_name = raw_role.get("name")
        raw_competencies = raw_role.get("competencies")
        if (
            not isinstance(role_key, str)
            or not isinstance(role_name, str)
            or not isinstance(raw_competencies, list)
        ):
            raise ValueError("each role needs key, name, and competencies")
        if role_key in seen_role_keys:
            raise ValueError("role keys must be unique")
        seen_role_keys.add(role_key)

        competencies: list[RoleCompetency] = []
        seen_competency_keys: set[str] = set()
        for raw_competency in raw_competencies:
            if not isinstance(raw_competency, dict):
                raise ValueError("each competency must be a mapping")
            competency_key = raw_competency.get("key")
            weight = raw_competency.get("weight")
            if (
                not isinstance(competency_key, str)
                or not isinstance(weight, int)
                or isinstance(weight, bool)
                or weight < 1
            ):
                raise ValueError("competencies need a key and positive integer weight")
            if competency_key in seen_competency_keys:
                raise ValueError("competency keys must be unique within a role")
            seen_competency_keys.add(competency_key)
            competencies.append(RoleCompetency(competency_key, weight))

        roles.append(Role(role_key, role_name, tuple(competencies)))
    return tuple(roles)


def score_coverage(
    role: Role,
    evidence_counts: Mapping[str, int],
) -> tuple[CompetencyCoverage, ...]:
    coverage_items: list[CompetencyCoverage] = []
    for competency in role.competencies:
        evidence_count = evidence_counts.get(competency.key, 0)
        if evidence_count <= 0:
            coverage: Coverage = "none"
            shortfall = 1.0
        elif evidence_count == 1:
            coverage = "weak"
            shortfall = 0.5
        else:
            coverage = "solid"
            shortfall = 0.0
        coverage_items.append(
            CompetencyCoverage(
                key=competency.key,
                weight=competency.weight,
                coverage=coverage,
                shortfall=shortfall,
            )
        )
    return tuple(coverage_items)
