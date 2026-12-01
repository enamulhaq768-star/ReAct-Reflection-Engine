from flask import Flask, render_template, request, jsonify
from agent import run_agent
import io, contextlib

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    q = request.json.get("query", "")
    # Agent ka print wala output pakro taake website pe dikh sake
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        ans = run_agent(q)
    trace = f.getvalue()
    return jsonify({"answer": ans, "trace": trace})

if __name__ == "__main__":
    app.run(debug=True)