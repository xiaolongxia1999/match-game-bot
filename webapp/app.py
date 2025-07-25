import os
from flask import Flask, jsonify, send_from_directory, request
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_BUILD_DIR = os.path.join(BASE_DIR, "frontend", "build")

app = Flask(__name__, static_folder=FRONTEND_BUILD_DIR, static_url_path="")

# 记录文件路径
STEP_RECORD_FILE = os.environ.get("STEP_RECORD_FILE", os.path.join(BASE_DIR, "..", "step_records", "round_0_steps.json"))

def load_steps(filename=None):
    if filename is None:
        filename = STEP_RECORD_FILE
    else:
        # 支持相对路径，安全校验
        abs_path = os.path.abspath(os.path.join(BASE_DIR, filename))
        base_root = os.path.abspath(os.path.join(BASE_DIR, ".."))
        if not abs_path.startswith(base_root):
            raise ValueError("文件路径越权")
        filename = abs_path
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

@app.route("/api/step_files")
def get_step_files():
    step_dir = os.path.join(BASE_DIR, "..", "step_records")
    files = [f for f in os.listdir(step_dir) if f.endswith("_steps.json")]
    return jsonify(files)

@app.route("/api/steps")
def get_steps():
    filename = request.args.get("file")
    steps = load_steps(filename)
    # 只返回摘要
    return jsonify([
        {
            "step": s["step"],
            "action": s["action"],
            "reward": s["reward"],
            "terminated": s["terminated"],
            "game_status": s.get("game_status"),
            "left_steps": s.get("left_steps")
        } for s in steps
    ])

@app.route("/api/step/<int:step_id>")
def get_step_detail(step_id):
    filename = request.args.get("file")
    steps = load_steps(filename)
    for s in steps:
        if s["step"] == step_id:
            return jsonify(s)
    return jsonify({"error": "not found"}), 404

@app.route("/api/list_json_files")
def list_json_files():
    dir_path = request.args.get("dir")
    if not dir_path:
        return jsonify({"error": "缺少dir参数"}), 400
    # 只允许访问BASE_DIR的上级目录以内，防止越权
    abs_dir = os.path.abspath(os.path.join(BASE_DIR, dir_path))
    base_root = os.path.abspath(os.path.join(BASE_DIR, ".."))
    if not abs_dir.startswith(base_root):
        return jsonify({"error": "目录越权"}), 403
    if not os.path.isdir(abs_dir):
        return jsonify({"error": "目录不存在"}), 404
    files = [f for f in os.listdir(abs_dir) if f.endswith(".json")]
    return jsonify(files)

# 前端静态文件
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/<path:path>")
def static_proxy(path):
    return send_from_directory(app.static_folder, path)

if __name__ == "__main__":
    app.run(debug=True) 