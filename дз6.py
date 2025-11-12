from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import ast

app = FastAPI(title="Simple Calc API")


class Expr(BaseModel):
    expr: str



@app.get("/add")
def add(a: float, b: float):
    return {"result": a + b}


@app.get("/sub")
def sub(a: float, b: float):
    return {"result": a - b}


@app.get("/mul")
def mul(a: float, b: float):
    return {"result": a * b}


@app.get("/div")
def div(a: float, b: float):
    if b == 0:
        raise HTTPException(status_code=400, detail="деление на ноль")
    return {"result": a / b}



def eval_expr(s: str) -> float:
    node = ast.parse(s, mode="eval")

    def walk(n):
        if isinstance(n, ast.Expression):
            return walk(n.body)

        if isinstance(n, ast.BinOp):
            left = walk(n.left)
            right = walk(n.right)
            if isinstance(n.op, ast.Add):
                return left + right
            if isinstance(n.op, ast.Sub):
                return left - right
            if isinstance(n.op, ast.Mult):
                return left * right
            if isinstance(n.op, ast.Div):
                if right == 0:
                    raise ZeroDivisionError("деление на ноль")
                return left / right
            raise ValueError("запрещенная операция")

        if isinstance(n, ast.UnaryOp):
            val = walk(n.operand)
            if isinstance(n.op, ast.UAdd):
                return +val
            if isinstance(n.op, ast.USub):
                return -val
            raise ValueError("запрещенная унарная операция")

        # числа: поддержим и старый ast.Num, и новый ast.Constant
        if isinstance(n, ast.Num):
            return float(n.n)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)

        # все остальное запрещаем
        raise ValueError("в выражении есть лишние элементы")

    return float(walk(node))


# два варианта использования calc:
# 1) POST /calc с телом {"expr": "(1+2)*3"}
# 2) GET  /calc?expr=(1+2)*3
@app.post("/calc")
def calc_post(body: Expr):
    try:
        res = eval_expr(body.expr)
        return {"expr": body.expr, "result": res}
    except ZeroDivisionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=400, detail="не удалось разобрать выражение")


@app.get("/calc")
def calc_get(expr: str):
    try:
        res = eval_expr(expr)
        return {"expr": expr, "result": res}
    except ZeroDivisionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=400, detail="не удалось разобрать выражение")


@app.get("/")
def root():
    return {
        "hello": "Calc API",
        "routes": [
            "/add?a=2&b=3",
            "/sub?a=5&b=1",
            "/mul?a=2&b=4",
            "/div?a=8&b=2",
            "/calc?expr=(1+2)*3+4/2",
            "POST /calc  {\"expr\": \"(1+2)*3\"}",
            "/docs  для Swagger UI",
        ],
    }
