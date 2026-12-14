"""Exercise the real December 9 example in Streamlit."""
from datetime import time
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_plan_comparison():
    app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=30).run()
    assert not app.exception and len(app.tabs) == 3
    app.time_input[0].set_value(time(17))
    app.time_input[1].set_value(time(21))
    buffers = app.sidebar.number_input
    buffers[0].set_value(20)
    buffers[1].set_value(40)
    app.run()
    key = "rating_155449-21919579"
    app.number_input(key=key).set_value(5).run()
    assert not app.exception
    assert any("score by +3" in item.value for item in app.info)
    assert list(app.tabs[2].dataframe[0].value["Event"]) == ["Startup Career Series: VC Panel"]
    assert len(app.tabs[2].dataframe[1].value) == 2
    app.button[0].click().run()
    assert app.number_input(key=key).value == 1
    app.text_input[0].set_value("no_such_event_507").run()
    assert not app.exception and app.info


def test_browse_window_and_heatmap():
    app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=30).run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["100", "100", "42"]
    table = app.dataframe[0].value
    assert "End date" not in table and "08:00" in set(table["Start"])
    app.checkbox[0].check().run()
    assert len(app.dataframe[0].value) == 42
    app.time_input[0].set_value(time(17))
    app.time_input[1].set_value(time(21)).run()
    assert len(app.dataframe[0].value) == 10
    assert any("7 simultaneous sessions" in m.value for m in app.markdown)
    assert "19:00–19:30" in app.get("html")[0].proto.body
    app.checkbox[0].uncheck().run()
    assert len(app.dataframe[0].value) == 100
