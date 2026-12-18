from streamlit.testing.v1 import AppTest
from pathlib import Path
import pytest
APP=str(Path(__file__).resolve().parents[1]/"app.py")

@pytest.mark.parametrize("page",["Dashboard","Data Exploration","Model Evaluation","Student Prediction"])
def test_navigation(page):
    app=AppTest.from_file(APP,default_timeout=30).run()
    app.radio(key="nav").set_value(page).run()
    assert not app.exception
    assert any(e.value==page for e in app.title)

def test_prediction_A_then_B():
    app=AppTest.from_file(APP,default_timeout=30).run()
    app.radio(key="nav").set_value("Student Prediction").run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception and len(app.metric)==3
    assert app.metric[0].label=="Default — SVR"
    app.radio(key="predict_scenario").set_value("B").run()
    assert not app.exception
    assert len(app.metric)==0
    app.number_input(key="B_G2").set_value(20)
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].label=="Default — G2 baseline"
    assert app.metric[0].value=="20.00 / 20"
    assert app.metric[2].value=="20.00 / 20"

def test_eval_B():
    app=AppTest.from_file(APP,default_timeout=30).run()
    app.radio(key="nav").set_value("Model Evaluation").run()
    app.radio(key="eval_scenario").set_value("B").run()
    assert not app.exception
    assert app.metric[0].value=="0.688"
