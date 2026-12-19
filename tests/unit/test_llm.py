from kurort_ai.llm.explain import guardrails, template_explanation


def test_template_is_grounded():
    text = template_explanation("Программа", [{"feature": "goal_match"}], ["passport:PRG-018"])
    result = guardrails(text, ["passport:PRG-018"])
    assert result["ok"] and "врач" in result["text"]


def test_guardrails_block_medical_advice_and_ungrounded():
    assert not guardrails("Я назначаю вам препарат и гарантирую излечение.", ["s"])["ok"]
    assert "no_sources" in guardrails("Достаточно длинное объяснение программы.", [])["violations"]
    assert "too_short" in guardrails("ок", ["s"])["violations"]
