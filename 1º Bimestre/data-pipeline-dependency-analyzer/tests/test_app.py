"""Testes da interface Streamlit sem navegador externo."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_sample_dashboard_and_task_change() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    assert not app.exception
    assert app.metric[0].value == "12"
    assert app.metric[2].value == "5 / 12"

    app.selectbox[0].set_value("archive_logs").run()
    assert not app.exception
    assert app.metric[2].value == "0 / 12"


def test_cycle_blocks_recovery() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.radio[0].set_value("Exemplo com ciclo").run()
    assert not app.exception
    assert "Dependência circular" in app.error[0].value
    assert not app.tabs


def test_import_waiting_state() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.radio[0].set_value("Importar JSON").run()
    assert not app.exception
    assert "Importe um JSON" in app.info[0].value
