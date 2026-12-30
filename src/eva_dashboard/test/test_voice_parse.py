from eva_dashboard.voice_cmd import VoiceSession, parse_command


def test_activate():
    assert parse_command("activer mode autonome") == "AUTONOMOUS"
    assert parse_command("Activer le mode autonome") == "AUTONOMOUS"


def test_deactivate():
    assert parse_command("désactiver mode autonome") == "MANUAL"


def test_ignored():
    assert parse_command("bonjour") is None
    assert parse_command("activer la climatisation") is None


def test_negation():
    assert parse_command("pas activer mode autonome") is None


def test_wake_word_required():
    s = VoiceSession()
    assert s.feed("activer le mode autonome", 0.0)[0] is None
    assert s.feed("confirmer", 1.0)[0] is None


def test_confirmation():
    s = VoiceSession()
    assert s.feed("véhicule activer mode autonome", 0.0)[0] is None
    assert s.feed("confirmer", 2.0)[0] == "AUTONOMOUS"


def test_wake_then_command():
    s = VoiceSession()
    s.feed("véhicule", 0.0)
    s.feed("activer le mode autonome", 2.0)
    assert s.feed("confirmer", 3.0)[0] == "AUTONOMOUS"


def test_cancel_and_timeout():
    s = VoiceSession()
    s.feed("véhicule activer mode autonome", 0.0)
    s.feed("annuler", 1.0)
    assert s.feed("confirmer", 2.0)[0] is None
    s.feed("véhicule activer mode autonome", 10.0)
    assert s.feed("confirmer", 30.0)[0] is None


def test_manual_is_immediate():
    assert VoiceSession().feed("désactiver mode autonome", 0.0)[0] == "MANUAL"


def test_negative_confirmation():
    session = VoiceSession()
    session.feed("vehicule activer mode autonome", 0.0)
    assert session.feed("pas confirmer", 1.0)[0] is None
    assert session.feed("confirmer", 2.0)[0] is None


def test_ambiguous_confirmation():
    for phrase in ("confirmer [unk]", "ne pas confirmer",
                   "confirmer annuler", "bonjour confirmer"):
        session = VoiceSession()
        session.feed("vehicule activer mode autonome", 0.0)
        assert session.feed(phrase, 1.0)[0] is None
        assert session.feed("confirmer", 2.0)[0] is None
