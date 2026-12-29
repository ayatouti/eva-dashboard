from eva_dashboard.voice_cmd import parse_command


def test_activate():
    assert parse_command("activer mode autonome") == "AUTONOMOUS"
    assert parse_command("Activer le mode autonome") == "AUTONOMOUS"


def test_deactivate():
    assert parse_command("désactiver mode autonome") == "MANUAL"


def test_ignored():
    assert parse_command("bonjour") is None
    assert parse_command("activer la climatisation") is None
