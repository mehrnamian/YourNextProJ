from pathlib import Path

from workers.analysis.scoring import load_roles, score_coverage

ROOT = Path(__file__).resolve().parents[3]


def test_role_taxonomy_contains_backend_and_frontend() -> None:
    roles = load_roles(ROOT / "taxonomy" / "roles-v1.yaml")

    assert {role.key for role in roles} == {"backend-developer", "frontend-developer"}
    backend = next(role for role in roles if role.key == "backend-developer")
    frontend = next(role for role in roles if role.key == "frontend-developer")
    assert backend.name == "Backend Developer"
    assert frontend.name == "Frontend Developer"


def test_coverage_is_none_weak_or_solid_deterministically() -> None:
    roles = load_roles(ROOT / "taxonomy" / "roles-v1.yaml")
    frontend = next(role for role in roles if role.key == "frontend-developer")

    first = score_coverage(
        frontend,
        {"language-typescript": 1, "frontend-react": 3},
    )
    second = score_coverage(
        frontend,
        {"frontend-react": 3, "language-typescript": 1},
    )

    assert first == second
    by_key = {item.key: item for item in first}
    assert by_key["language-typescript"].coverage == "weak"
    assert by_key["frontend-react"].coverage == "solid"
    assert by_key["frontend-nextjs"].coverage == "none"
