from tools import safe_calculate, execute_tool

def test_calculate():
    assert safe_calculate("482000*0.12") == 57840
def test_no_eval():
    assert "ERROR" in execute_tool("calculate", '{"expression":"__import__(\\"os\\").system(\\"whoami\\")"}')
def test_bad_json():
    assert "ERROR" in execute_tool("query_sales", "{bad json")
