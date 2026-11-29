import pytest

from gtm_agent.inbox.classifier import classify
from gtm_agent.inbox.models import Classification

COMMERCIAL_REASON = "matched lead-signal rule: commercial_intent"


def test_german_price_question_is_a_lead_by_commercial_intent():
    classification, reason = classify("Was kostet das?")
    assert classification is Classification.LEAD
    assert reason == COMMERCIAL_REASON


@pytest.mark.parametrize(
    "word",
    ["Angebot", "Preis", "Kosten", "kostet", "Termin", "Beratung", "Vertrag", "Demo"],
)
def test_german_commercial_word_matches_as_whole_word(word):
    classification, reason = classify(f"Ich hätte gern ein {word} für unser Team, bitte.")
    assert classification is Classification.LEAD
    assert reason == COMMERCIAL_REASON


@pytest.mark.parametrize("word", ["ANGEBOT", "preis", "KoSteN"])
def test_german_commercial_word_is_case_insensitive(word):
    classification, reason = classify(f"Könnt ihr mir bitte ein {word} schicken?")
    assert classification is Classification.LEAD
    assert reason == COMMERCIAL_REASON


def test_german_commercial_word_must_be_whole_word():
    # "Terminal" must not trigger the "Termin" rule.
    _, reason = classify("Ich nutze das Terminal für die Installation des Moduls.")
    assert reason != COMMERCIAL_REASON


def test_german_message_with_two_urls_is_still_spam():
    classification, reason = classify(
        "Was kostet das? Ein Angebot bitte: http://spam1.example und http://spam2.example"
    )
    assert classification is Classification.SPAM_OR_IRRELEVANT
    assert reason == "matched spam rule: url_flood"
