import pytest

from src.visualization.physics_sim import (
    FluidSimulator,
    ImpactSimulator,
    TippingSimulator,
    get_simulator,
)

FRAME_KEYS = {"time", "objects", "annotations", "vectors", "highlights"}


@pytest.mark.parametrize(
    "damage_type, expected",
    [
        ("impact", ImpactSimulator),
        ("tipping", TippingSimulator),
        ("fluid", FluidSimulator),
        ("something_else", ImpactSimulator),
    ],
)
def test_get_simulator_selects_by_damage_type(damage_type, expected):
    assert isinstance(get_simulator(damage_type), expected)


@pytest.mark.parametrize("damage_type", ["impact", "tipping", "fluid"])
def test_simulate_with_empty_params_uses_defaults(damage_type):
    frames = get_simulator(damage_type).simulate({})
    assert frames
    for frame in frames:
        assert set(frame) == FRAME_KEYS


@pytest.mark.parametrize("damage_type", ["impact", "tipping", "fluid"])
def test_frame_times_never_go_backwards(damage_type):
    times = [f["time"] for f in get_simulator(damage_type).simulate({})]
    assert times == sorted(times)


@pytest.mark.parametrize(
    "damage_type, duration, fps",
    [("tipping", 3.0, 30), ("tipping", 1.0, 10), ("fluid", 4.0, 30), ("fluid", 2.0, 15)],
)
def test_duration_and_fps_set_the_frame_count(damage_type, duration, fps):
    frames = get_simulator(damage_type).simulate({}, duration=duration, fps=fps)
    assert len(frames) == int(duration * fps)


def test_impact_starts_before_contact_and_ends_after():
    frames = ImpactSimulator().simulate({"impact_velocity_mps": 20})
    times = [f["time"] for f in frames]
    assert times[0] < 0 < times[-1]
    assert 0 in times


def test_impact_velocity_vector_is_a_unit_direction_with_label():
    frames = ImpactSimulator().simulate({"impact_velocity_mps": 20, "impact_angle_deg": 30})
    approach = frames[0]["vectors"][0]
    direction = approach["direction"]
    assert (direction["x"] ** 2 + direction["y"] ** 2) ** 0.5 == pytest.approx(1.0)
    assert approach["magnitude"] == 20
    assert approach["label"] == "20.0 m/s"


def test_impact_projectile_approaches_the_impact_point():
    point = {"x": 0.4, "y": 0.6}
    frames = ImpactSimulator().simulate({"impact_point": point})
    projectiles = [o for f in frames for o in f["objects"] if o["type"] == "projectile"]
    start, end = projectiles[0], projectiles[-1]

    def distance(p):
        return ((p["x"] - point["x"]) ** 2 + (p["y"] - point["y"]) ** 2) ** 0.5

    assert distance(start) > distance(end)


def test_impact_crack_count_is_surface_specific_with_default():
    sim = ImpactSimulator()
    assert sim._get_crack_count("glass") > sim._get_crack_count("wood")
    assert sim._get_crack_count("not-a-surface") == 6


@pytest.mark.parametrize(
    "damage_type, params",
    [
        ("impact", {"impact_velocity_mps": "fast"}),
        ("impact", {"impact_velocity_mps": 0}),
        ("impact", {"impact_velocity_mps": None, "impact_angle_deg": "45 degrees"}),
        ("impact", {"impact_point": "center"}),
        ("impact", {"impact_point": {"x": 0.4}}),
        ("impact", {"surface_type": ["glass"]}),
        ("tipping", {"object_height": "tall", "center_of_mass": [0.5, 0.5]}),
        ("tipping", {"tipping_direction": None}),
        ("fluid", {"flow_rate": "0.5", "duration_hours": None}),
        ("fluid", {"source_point": {"x": "a", "y": "b"}}),
        ("fluid", {"spread_factor": float("nan")}),
    ],
)
def test_simulators_fall_back_on_unusable_param_values(damage_type, params):
    frames = get_simulator(damage_type).simulate(params)
    assert frames
    assert all(FRAME_KEYS <= set(frame) for frame in frames)


def test_get_simulator_tolerates_non_string_damage_type():
    assert isinstance(get_simulator(["impact"]), ImpactSimulator)
    assert isinstance(get_simulator(None), ImpactSimulator)
