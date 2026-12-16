"""Testes da interface Streamlit com AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_dashboard_default_and_change_objective() -> None:
    app = AppTest.from_file(str(APP), default_timeout=15).run()
    assert not app.exception
    assert app.metric[0].value == "12"
    assert "SPT" in app.success[0].value
    app.selectbox[0].set_value("Cumprir prazos (SLA)").run()
    assert not app.exception
    assert "EDD" in app.success[0].value
    assert app.metric[3].value == "100.0%"


def test_worker_count_and_detail_policy() -> None:
    app = AppTest.from_file(str(APP), default_timeout=15).run()
    app.slider[0].set_value(3).run()
    assert not app.exception
    app.selectbox[1].set_value("FCFS").run()
    assert not app.exception
    assert any("FCFS" in element.value for element in app.markdown)


def test_import_waiting_state() -> None:
    app = AppTest.from_file(str(APP), default_timeout=15).run()
    app.radio[0].set_value("Importar JSON").run()
    assert not app.exception
    assert "Importe uma carga" in app.info[0].value
