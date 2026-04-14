"""
C-ROSP L0 风险诊断 - 后端 v2
Flask + 飞书多维表格 + 裂变追踪
启动: python app.py
"""
import json, time, hashlib, requests, os, re
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# 静态文件路径 - 兼容 Railway / Docker 等环境
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(_BASE_DIR, "..", "frontend")
if not os.path.isdir(STATIC_DIR):
    # fallback: 试试同级 frontend 目录
    STATIC_DIR = os.path.join(_BASE_DIR, "frontend")
app = Flask(__name__, static_folder=STATIC_DIR)
CORS(app)

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "method_not_allowed", "path": request.path, "method": request.method}), 405

# ── 微信小程序配置 ──
WX_APPID = os.environ.get("WX_APPID", "wx1e6649493ccca819")
WX_SECRET = os.environ.get("WX_SECRET", "1d3dfd73649d55487e2f67debb897154")

# ── 微信公众号配置（同appid/secret，用于文章发布）──
WX_MP_APPID = os.environ.get("WX_MP_APPID", "wx1e6649493ccca819")
WX_MP_SECRET = os.environ.get("WX_MP_SECRET", "1d3dfd73649d55487e2f67debb897154")

_wx_token_cache = {"token": None, "expires": 0}

def get_wx_access_token():
    """获取微信公众号 access_token"""
    if _wx_token_cache["token"] and time.time() < _wx_token_cache["expires"]:
        return _wx_token_cache["token"]
    resp = requests.get(
        "https://api.weixin.qq.com/cgi-bin/token",
        params={"grant_type": "client_credential", "appid": WX_MP_APPID, "secret": WX_MP_SECRET}
    )
    data = resp.json()
    if "access_token" in data:
        _wx_token_cache["token"] = data["access_token"]
        _wx_token_cache["expires"] = time.time() + data.get("expires_in", 7200) - 300
        return _wx_token_cache["token"]
    else:
        raise Exception(f"获取access_token失败: {data}")

def wx_create_draft(title, author, content_html, digest="", thumb_media_id="", show_cover=0):
    """创建微信草稿"""
    token = get_wx_access_token()
    article = {
        "title": title,
        "author": author or "见微风险",
        "content": content_html,
        "content_source_url": "",
        "digest": digest,
        "need_open_comment": 0,
        "only_fans_can_comment": 0
    }
    if thumb_media_id:
        article["thumb_media_id"] = thumb_media_id
        article["show_cover_pic"] = show_cover
    resp = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}",
        json={"articles": [article]}
    )
    return resp.json()

def wx_publish(media_id):
    """从草稿发布"""
    token = get_wx_access_token()
    resp = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/freepublish/submit?access_token={token}",
        json={"media_id": media_id}
    )
    return resp.json()

def md_to_wechat_html(md_content):
    """简易 Markdown → 微信HTML"""
    html = md_content
    # 标题
    html = re.sub(r'^### (.+)$', r'<h3 style="font-size:18px;font-weight:bold;margin:24px 0 12px;color:#333">\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2 style="font-size:20px;font-weight:bold;margin:28px 0 14px;color:#1a1a2e">\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1 style="font-size:24px;font-weight:bold;margin:32px 0 16px;color:#1a1a2e">\1</h1>', html, flags=re.MULTILINE)
    # 粗体/斜体
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    # 引用
    html = re.sub(r'^> (.+)$', r'<blockquote style="border-left:3px solid #3b82f6;padding:8px 16px;margin:16px 0;color:#555;background:#f8f9fa">\1</blockquote>', html, flags=re.MULTILINE)
    # 分割线
    html = re.sub(r'^---$', '<hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0">', html, flags=re.MULTILINE)
    # 列表
    html = re.sub(r'^- (.+)$', r'<li style="margin:6px 0;color:#333">\1</li>', html, flags=re.MULTILINE)
    # 段落（非标签行包p）
    lines = html.split('\n')
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith('<'):
            result.append(f'<p style="font-size:15px;line-height:1.8;color:#333;margin:12px 0">{stripped}</p>')
        else:
            result.append(line)
    # 包裹样式
    body = '\n'.join(result)
    wrapper = '<section style="max-width:677px;margin:0 auto;font-family:-apple-system,PingFang SC,Microsoft YaHei,sans-serif;padding:20px">'
    return wrapper + body + '</section>'

# ── 飞书配置 ──
FEISHU_APP_ID = os.environ.get("FEISHU_APP_ID", "cli_a9513e877d789bd7")
FEISHU_APP_SECRET = os.environ.get("FEISHU_APP_SECRET", "6Bv5LP3XVDlAg1puXgOC8HkzC0n8hC6E")
FEISHU_APP_TOKEN = os.environ.get("FEISHU_APP_TOKEN", "Z4XTbm5cTa6rhTsUtrMcYrWinrf")
FEISHU_TABLE_ID = os.environ.get("FEISHU_TABLE_ID", "tbl22VL6DZb8dkVW")

_token_cache = {"token": None, "expires": 0}

def get_feishu_token():
    if _token_cache["token"] and time.time() < _token_cache["expires"]:
        return _token_cache["token"]
    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET}
    )
    data = resp.json()
    _token_cache["token"] = data["tenant_access_token"]
    _token_cache["expires"] = time.time() + 7000
    return _token_cache["token"]

# ── 诊断ID生成 ──
def gen_diagnosis_id():
    ts = str(int(time.time() * 1000))
    return hashlib.md5(ts.encode()).hexdigest()[:10].upper()

# ── 发现匹配引擎（对齐小程序选项值）──
DISCOVERIES = [
    {
        "name": "静态策略陷阱",
        "triggers": lambda a: a["q11"] in ["一年以前", "没怎么调过"],
        "template": "你已经{period}没有调整过风险策略了。但过去这段时间里，大宗商品市场经历了多轮剧烈波动。你的策略在用昨天的战场应对今天的战斗。",
        "params": lambda a: {"period": "一年以上" if a["q11"] == "没怎么调过" else "将近一年"},
        "card": "你的风险策略已经{period}没更新了，但市场每个月都在变。",
        "priority": 7
    },
    {
        "name": "隐性集中度炸弹",
        "triggers": lambda a: a["q9"] in ["50-70%", "70%以上"] or a["q10"] in ["很难找到", "不可能"],
        "template": "{dep_desc}这意味着一次{risk_desc}就可能让你的业务量大幅缩水。你依赖的不是合作关系，是运气。",
        "params": lambda a: {
            "dep_desc": "你的前几大客户集中度很高。" if a["q9"] in ["50-70%", "70%以上"] else "你非常依赖现有的供应商/物流商关系。",
            "risk_desc": "大客户违约" if a["q9"] in ["50-70%", "70%以上"] else "供应商突然断供"
        },
        "card": "你的业务集中度很高，一次{risk_desc}就可能让你措手不及。",
        "priority": 8
    },
    {
        "name": "物流黑箱",
        "triggers": lambda a: a["q7"] in ["1-3月", "3月以上"] and a["q8"] in ["经常", "常态"],
        "template": "你的货物在{period}的运输周期里频繁遇到意外状况。你的物流风险不是一个概率数字 — 它是{period}里每一天都可能发生的随机事件，而你对这个过程几乎没有可见性。",
        "params": lambda a: {"period": a["q7"]},
        "card": "你的货物在{period}的运输中频繁出状况，但你对这个过程几乎没有可见性。",
        "priority": 9
    },
    {
        "name": "决策盲区",
        "triggers": lambda a: a["q4"] in ["拍板直觉", "算利润"] and a["q12"] == "说不清",
        "template": "你做交易决策时没有系统性的风险评估，同时你说不清自己最薄弱的环节在哪。这两件事碰在一起意味着 — 你可能一直在承担你不知道的风险。",
        "params": lambda a: {},
        "card": "你凭经验和直觉做决策，但说不清自己的风险在哪。",
        "priority": 9
    },
    {
        "name": "感知折旧",
        "triggers": lambda a: a["q5"] in ["有且不小", "经常"] and a["q11"] in ["一年以前", "没怎么调过"],
        "template": "你经历过因为没预料到的事情吃亏，但之后也没有调整策略。这不是你的问题 — 是人的风险感知会随时间自动衰减。每一次没出事，你心里的风险权重就在往下调，直到下一次冲击来临。",
        "params": lambda a: {},
        "card": "你吃过亏，但风险感知会让你慢慢忘记那次痛。",
        "priority": 8
    },
    {
        "name": "裸奔交易",
        "triggers": lambda a: a["q3"] in ["基本现货", "现货为主偶尔对冲"] and a["q5"] in ["有且不小", "经常"],
        "template": "你以现货交易为主，没有系统的套保策略，同时你过去一年因为没想到的事情吃过亏。这两个事实加在一起 — 你的价格风险几乎是完全裸露的。",
        "params": lambda a: {},
        "card": "你的现货交易几乎没有对冲，价格风险是裸露的。",
        "priority": 7
    },
    {
        "name": "关系依赖症",
        "triggers": lambda a: a["q10"] == "不可能" and a["q9"] in ["50-70%", "70%以上"],
        "template": "你的客户/供应商集中度很高，同时你觉得跟他们的关系很稳定所以不会出问题。但关系是人建立的，人会变。把企业的生存押在关系上，比押在市场上更危险 — 因为市场至少有数据可以追踪。",
        "params": lambda a: {},
        "card": "你押注在关系上，但关系比市场更难预测。",
        "priority": 8
    },
    {
        "name": "隐性成本吞噬",
        "triggers": lambda a: a["q8"] in ["经常", "常态"] and a["q7"] != "一周内",
        "template": "你的物流环节频繁出状况，而且运输周期不短。你可能已经把这些当成了'正常的运营成本'。但这些'正常'的损耗累积起来，可能在不知不觉中吃掉了你很大一部分利润。",
        "params": lambda a: {},
        "card": "物流中的'正常损耗'可能在悄悄吃掉你的利润。",
        "priority": 6
    },
    {
        "name": "痛过但没醒",
        "triggers": lambda a: a["q5"] in ["有且不小", "经常"] and a["q12"] != "说不清",
        "template": "你吃过亏，也知道自己的薄弱环节在{weakness}。但你知道了却没有行动。这就是'知道'和'行动'之间的鸿沟 — 不是你不想做，是你的风险感知在每一次没出事的时候都在悄悄告诉你'其实没那么严重'。",
        "params": lambda a: {"weakness": {"市场判断": "市场走势判断", "资金流动性": "资金/流动性", "物流供应链": "物流/供应链"}.get(a["q12"], "某个环节")},
        "card": "你知道自己的弱点在{weakness}，但知道不等于行动。",
        "priority": 7
    },
    {
        "name": "沉默的风险",
        "triggers": lambda a: a["q5"] == "没有" and a["q11"] in ["一年以前", "没怎么调过"],
        "template": "你说过去一年没有因为没想到的事情吃亏，但你也很久没有调整过风险策略了。有两种可能：要么你的运气确实很好，要么你已经把一些风险事件合理化了。无论是哪种，你都在一个没有预警的状态下运行。",
        "params": lambda a: {},
        "card": "很久没出事 ≠ 安全，可能只是风险还没兑现。",
        "priority": 6
    },
]

def match_discoveries(answers):
    matched = []
    for d in DISCOVERIES:
        try:
            if d["triggers"](answers):
                score = d["priority"]
                card_text = d["card"].format(**d["params"](answers))
                full_text = d["template"].format(**d["params"](answers))
                matched.append({"name": d["name"], "card": card_text, "full": full_text, "score": score})
        except Exception:
            continue
    matched.sort(key=lambda x: x["score"], reverse=True)
    return matched[:2]

# ── 行业统计 + 团队数据（内存版，后期换数据库） ──
_stats = {"total": 0}
_team_store = {}  # team_id -> [{"answers": {...}, "diag_id": "..."}]

def get_industry_stats(answers):
    """返回行业对标数据（前期用估算，后期用真实数据）"""
    _stats["total"] += 1
    # 基于答案的简单对标（对齐小程序选项值）
    risk_score = 0
    if answers.get("q3") in ["基本现货", "现货为主偶尔对冲"]: risk_score += 2
    if answers.get("q5") in ["有且不小", "经常"]: risk_score += 2
    if answers.get("q7") in ["1-3月", "3月以上"]: risk_score += 1
    if answers.get("q8") in ["经常", "常态"]: risk_score += 2
    if answers.get("q9") in ["50-70%", "70%以上"]: risk_score += 2
    if answers.get("q11") in ["一年以前", "没怎么调过"]: risk_score += 2
    if answers.get("q12") == "说不清": risk_score += 1
    if answers.get("q10") in ["很难找到", "不可能"]: risk_score += 1

    if risk_score <= 3: rank = "前 20%"
    elif risk_score <= 6: rank = "前 40%"
    elif risk_score <= 9: rank = "后 40%"
    else: rank = "后 20%"

    return {
        "total_tested": _stats["total"],
        "your_rank": rank,
        "risk_score": risk_score
    }

# ── 飞书写入 ──
def save_to_feishu(answers, discoveries, contact=None, diagnosis_id=None, inviter_id=None, team_id=None, source=None):
    token = get_feishu_token()

    fields = {
        "提交时间": int(datetime.now().timestamp() * 1000),
        "Q1品种": answers.get("q1", ""),
        "Q2规模": answers.get("q2", ""),
        "Q3现货/期现": answers.get("q3", ""),
        "Q4决策方式": answers.get("q4", ""),
        "Q5吃过亏": answers.get("q5", ""),
        "Q6具体案例": answers.get("q6", ""),
        "Q7运输周期": answers.get("q7", ""),
        "Q8物流意外": answers.get("q8", ""),
        "Q9客户集中度": answers.get("q9", ""),
        "Q10供应商断供反应": answers.get("q10", ""),
        "Q11策略更新": answers.get("q11", ""),
        "Q12最弱环节": answers.get("q12", ""),
        "Q13了解意愿": answers.get("q13", ""),
        "触发发现": " / ".join([d["name"] for d in discoveries]) if discoveries else "无匹配",
        "发现文案": discoveries[0]["full"] if discoveries else "",
    }

    if contact:
        fields["微信昵称"] = contact.get("nickname", "")
        fields["公司名称"] = contact.get("company", "")
        fields["联系方式"] = contact.get("contact", "")
    if inviter_id:
        fields["邀请人ID"] = inviter_id
    if team_id:
        fields["团队ID"] = team_id
    if source:
        fields["来源"] = source

    resp = requests.post(
        f"https://open.feishu.cn/open-apis/bitable/v1/apps/{FEISHU_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={"fields": fields}
    )
    return resp.json()

# ── API ──
@app.route("/", methods=["GET"])
def index():
    try:
        # 优先用文件系统
        index_path = os.path.join(app.static_folder, "index.html")
        if os.path.exists(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return f.read(), 200, {"Content-Type": "text/html; charset=utf-8"}
        # fallback: 嵌入式 HTML（Railway 等环境 frontend 目录可能不存在）
        try:
            from embedded_frontend import INDEX_HTML
            return INDEX_HTML, 200, {"Content-Type": "text/html; charset=utf-8"}
        except ImportError:
            return jsonify({"error": "no frontend available", "static_folder": app.static_folder}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/assets/<path:filename>")
def serve_assets(filename):
    assets_dir = os.path.join(_BASE_DIR, "..", "assets")
    return send_from_directory(assets_dir, filename)

@app.route("/health")
def health():
    base = os.path.dirname(os.path.abspath(__file__))
    root = os.path.join(base, "..")
    return jsonify({
        "status": "ok",
        "cwd": os.getcwd(),
        "base_dir": base,
        "root_dir": root,
        "root_files": os.listdir(root) if os.path.isdir(root) else [],
        "static_dir": STATIC_DIR,
        "static_exists": os.path.isdir(STATIC_DIR),
        "index_exists": os.path.exists(os.path.join(STATIC_DIR, "index.html")),
        "frontend_ls": os.listdir(STATIC_DIR) if os.path.isdir(STATIC_DIR) else [],
    })

# ── 微信小程序登录 ──
@app.route("/api/wx-login", methods=["POST"])
def wx_login():
    code = request.json.get("code", "")
    if not code:
        return jsonify({"error": "missing code"}), 400

    resp = requests.get(
        "https://api.weixin.qq.com/sns/jscode2session",
        params={
            "appid": WX_APPID,
            "secret": WX_SECRET,
            "js_code": code,
            "grant_type": "authorization_code"
        }
    )
    data = resp.json()

    if "openid" in data:
        return jsonify({"openid": data["openid"]})
    else:
        print(f"微信登录失败: {data}")
        return jsonify({"error": "wx_login_failed", "detail": data}), 500

# ── 行业统计 ──
@app.route("/api/stats")
def stats():
    return jsonify({
        "total_tested": _stats["total"]
    })

@app.route("/api/diagnose", methods=["POST"])
def diagnose():
    data = request.json
    answers = data.get("answers", {})
    contact = data.get("contact", {})
    inviter_id = data.get("inviter_id", "")
    team_id = data.get("team_id", "")
    source = data.get("source", "直接访问")

    discoveries = match_discoveries(answers)
    stats = get_industry_stats(answers)
    diag_id = gen_diagnosis_id()

    # 团队数据存储
    effective_team = team_id or diag_id  # 如果没有team_id，用自己的diag_id作为团队起始
    if effective_team not in _team_store:
        _team_store[effective_team] = []
    _team_store[effective_team].append({"answers": answers, "diag_id": diag_id})
    team_members = _team_store[effective_team]

    try:
        save_to_feishu(answers, discoveries, contact, diag_id, inviter_id, effective_team, source)
    except Exception as e:
        print(f"飞书写入失败: {e}")

    return jsonify({
        "success": True,
        "diagnosis_id": diag_id,
        "discoveries": [
            {"name": d["name"], "card": d["card"], "full": d["full"]}
            for d in discoveries
        ],
        "stats": stats,
        "team_members": [m["answers"] for m in team_members]
    })

# ── 微信公众号发布 API ──

@app.route("/api/wx/token", methods=["GET"])
def wx_token_check():
    """测试access_token是否可用"""
    try:
        token = get_wx_access_token()
        return jsonify({"success": True, "token_prefix": token[:10] + "..."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/wx/publish", methods=["POST"])
def wx_publish_article():
    """
    发布文章到公众号
    请求体: {"title": "...", "author": "...", "content_md": "markdown内容", "digest": "摘要"}
    流程: Markdown → HTML → 创建草稿 → 发布
    """
    data = request.json or {}
    title = data.get("title", "").strip()
    content_md = data.get("content_md", "").strip()
    author = data.get("author", "见微风险")
    digest = data.get("digest", "")[:120]

    if not title or not content_md:
        return jsonify({"success": False, "error": "title和content_md必填"}), 400

    try:
        content_html = md_to_wechat_html(content_md)
        draft_result = wx_create_draft(title, author, content_html, digest)
        if "media_id" in draft_result:
            media_id = draft_result["media_id"]
            # 直接发布
            pub_result = wx_publish(media_id)
            return jsonify({
                "success": True,
                "media_id": media_id,
                "publish_result": pub_result
            })
        else:
            return jsonify({"success": False, "error": "创建草稿失败", "detail": draft_result}), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/wx/draft", methods=["POST"])
def wx_create_draft_only():
    """
    仅创建草稿（不发布），供审核
    请求体: {"title": "...", "author": "...", "content_md": "markdown内容", "digest": "摘要"}
    """
    data = request.json or {}
    title = data.get("title", "").strip()
    content_md = data.get("content_md", "").strip()
    author = data.get("author", "见微风险")
    digest = data.get("digest", "")[:120]

    if not title or not content_md:
        return jsonify({"success": False, "error": "title和content_md必填"}), 400

    try:
        content_html = md_to_wechat_html(content_md)
        result = wx_create_draft(title, author, content_html, digest)
        return jsonify({"success": "media_id" in result, "result": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
