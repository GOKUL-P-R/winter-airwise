from prompt import (
    build_context,
    build_system_instruction,
    limit_text,
    prepare_history,
    MAX_INPUT_LENGTH,
)

def test_context_contains_location_and_lifestyle():
    context = build_context("Palakkad", "Family with children", "Public transport", "Apartment", "No-cost", "Under 1 hour")
    assert "Palakkad" in context
    assert "Family with children" in context
    assert "Public transport" in context

def test_empty_location_falls_back_to_not_specified():
    context = build_context("", "Individual", "Walk / cycle", "Apartment", "No-cost", "Mostly indoors")
    assert "Location: Not specified" in context

def test_input_length_limit():
    assert len(limit_text("x" * 1200, MAX_INPUT_LENGTH)) == 1000

def test_none_input_is_safe():
    assert limit_text(None, 100) == ""

def test_history_is_limited_and_roles_converted():
    messages = [{"role": "user", "content": f"question {i}"} for i in range(10)]
    history = prepare_history(messages, max_messages=6)
    assert len(history) == 6
    assert history[0]["role"] == "user"
    assert history[-1]["parts"][0]["text"] == "question 9"

def test_system_instruction_contains_challenge_requirements():
    rules = build_system_instruction()
    assert "indoor air-quality" in rules
    assert "direct impact" in rules
    assert "live AQI" in rules
