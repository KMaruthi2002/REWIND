import pytest

from src.api.server import _build_viz_prompt


@pytest.mark.parametrize(
    "analysis",
    [
        {"damage_description": None, "reconstruction": {"narrative": "x"}},
        {"reconstruction": {"narrative": 123}},
        {"reconstruction": {"narrative": None}},
        {"reconstruction": {"narrative": "x"}, "visualization_hints": None},
        {"reconstruction": {"narrative": "x"}, "visualization_hints": {"vectors": "up"}},
    ],
)
def test_build_viz_prompt_tolerates_malformed_model_fields(analysis):
    prompt = _build_viz_prompt(analysis, "impact")
    assert prompt.startswith("Technical forensic reconstruction diagram of a impact event.")


def test_build_viz_prompt_includes_vectors_and_trajectories():
    prompt = _build_viz_prompt(
        {
            "damage_description": "cracked pane",
            "reconstruction": {"narrative": "struck from the left"},
            "visualization_hints": {"vectors": ["a", "b"], "trajectories": ["t1"]},
        },
        "impact",
    )
    assert "Force vectors: a, b" in prompt
    assert "Trajectories: t1" in prompt
