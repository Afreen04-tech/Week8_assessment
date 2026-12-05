import ast, operator, json, sqlite3
from pathlib import Path

DB = Path(__file__).with_name("sales.db")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
       ast.UAdd: operator.pos}

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("CREATE TABLE IF NOT EXISTS sales(month TEXT PRIMARY KEY, amount REAL)")
        con.executemany("INSERT OR IGNORE INTO sales VALUES (?,?)",
                        [("March", 482000), ("April", 510000), ("May", 495000)])

def safe_calculate(expression):
    def visit(node):
        if isinstance(node, ast.Expression): return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float): return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(b) > 8: raise ValueError("Exponent too large")
            return OPS[type(node.op)](a, b)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS: return OPS[type(node.op)](visit(node.operand))
        raise ValueError("Unsupported expression")
    if len(expression) > 100: raise ValueError("Expression too long")
    return visit(ast.parse(expression, mode="eval"))

def query_sales(month):
    init_db()
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as con:
        row = con.execute("SELECT amount FROM sales WHERE lower(month)=lower(?)", (month,)).fetchone()
    if not row: raise ValueError(f"No sales data for {month}")
    return row[0]

def search_kb(query):
    docs = ["Remote work policy: employees may work remotely with manager approval.",
            "Leave policy: submit leave requests through the HR portal."]
    hits = [d for d in docs if any(w.lower() in d.lower() for w in query.split())]
    return hits or ["No matching knowledge-base document found."]

def draft_email(to, subject, body):
    return {"status":"DRAFT_ONLY", "to":to, "subject":subject, "body":body}

TOOLS = {
 "query_sales":{"schema":{"type":"object","properties":{"month":{"type":"string"}},"required":["month"]},"risk":"READ","fn":query_sales},
 "search_kb":{"schema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]},"risk":"READ","fn":search_kb},
 "calculate":{"schema":{"type":"object","properties":{"expression":{"type":"string"}},"required":["expression"]},"risk":"READ","fn":safe_calculate},
 "draft_email":{"schema":{"type":"object","properties":{"to":{"type":"string"},"subject":{"type":"string"},"body":{"type":"string"}},"required":["to","subject","body"]},"risk":"WRITE","fn":draft_email},
}

def execute_tool(name, raw_args):
    if name not in TOOLS: return f"ERROR: unknown tool {name}"
    try:
        args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
        if not isinstance(args, dict): raise ValueError("Arguments must be a JSON object")
        required = TOOLS[name]["schema"]["required"]
        if any(k not in args for k in required): raise ValueError("Missing required argument")
        return TOOLS[name]["fn"](**args)
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"
