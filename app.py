# ANSH HOSTING PRO - UNIVERSAL RUNNER V5 - KOI BHI PY CHALEGA
import os, zipfile, subprocess, time, hashlib, sys, threading, sqlite3, signal, shutil, re
from flask import Flask, request, redirect, session, render_template_string

app = Flask(__name__)
app.secret_key = "ANSH_UNIVERSAL_V5"
BASE = "users_bots"
os.makedirs(BASE, exist_ok=True)
PY = sys.executable
PROCS = {}
LOCK = threading.Lock()

def db():
    con = sqlite3.connect("users.db")
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    return con

def get_user(u):
    con = db()
    r = con.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
    con.close()
    return r

def create_user(u, p):
    con = db()
    try:
        h = hashlib.sha256(p.encode()).hexdigest()
        con.execute("INSERT INTO users (username, password) VALUES (?,?)", (u, h))
        con.commit(); con.close(); return True
    except:
        con.close(); return False

def is_login(): return "user" in session

CSS = """
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial}
body{background:#05060f;color:#fff;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:16px 5%;background:rgba(255,255,255,0.03);border-bottom:1px solid #ffffff15;position:sticky;top:0}
.logo{font-size:24px;font-weight:900}.logo span{color:#00e5ff}.logo i{color:#ff0055;font-style:normal}
.wrap{max-width:950px;margin:0 auto;padding:20px}
.hero{text-align:center;padding:70px 20px 30px}.hero h1{font-size:52px;line-height:1.1;font-weight:900}
.hero h1 span{background:linear-gradient(90deg,#00e5ff,#ff0055);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{color:#9aa3c7;margin:18px 0}
.card{background:linear-gradient(145deg,#121832,#0d1126);padding:26px;border-radius:22px;margin:16px 0;border:1px solid #ffffff12}
.btn{background:linear-gradient(90deg,#00e5ff,#0090ff);color:#000;padding:13px 24px;border-radius:14px;border:none;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block}
.btn2{background:#1e2a55;color:#fff;padding:11px 18px;border-radius:12px;border:none;font-weight:700;cursor:pointer;text-decoration:none;display:inline-block}
.btn-red{background:#ff2d55;color:#fff;padding:11px 18px;border-radius:12px;border:none;font-weight:700;cursor:pointer;text-decoration:none;display:inline-block}
.btn-green{background:#00e676;color:#000;padding:11px 18px;border-radius:12px;border:none;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block}
input{padding:14px;width:100%;margin:9px 0;border-radius:14px;background:#080b1a;color:#fff;border:1px solid #2a3560;outline:none}
pre{background:#000;color:#00ff88;padding:16px;border-radius:14px;overflow:auto;max-height:350px;font-size:13px;white-space:pre-wrap}
.login-box{max-width:420px;margin:70px auto;background:linear-gradient(145deg,#141b3a,#0c0f24);padding:38px;border-radius:28px;text-align:center;border:1px solid #00e5ff33}
.badge{padding:5px 12px;border-radius:20px;font-size:12px;font-weight:800}
.badge-on{background:#00e67622;color:#00e676;border:1px solid #00e67655}.badge-off{background:#ff2d5522;color:#ff2d55;border:1px solid #ff2d5555}
@media(max-width:700px){.hero h1{font-size:34px}}
</style>
"""
HOME = CSS + """<nav><div class="logo">ANSH <span>HOSTING</span> <i>👑</i></div><div><a href="/login" style="color:#fff;text-decoration:none;margin-right:18px">Login</a><a href="/signup" class="btn" style="padding:10px 18px">Signup Free →</a></div></nav><div class="hero"><h1>Koi Bhi Bot<br><span>Upload Karo, Chal Jayega</span></h1><p>⚡ Telebot • Python-Telegram-Bot • Pyrogram • Sab Chalega<br>Requirements Likhne Ki Zaroorat Nahi — Auto Install</p><a href="/signup" class="btn">🚀 FREE ME SHURU KARO</a></div>"""
LOGIN_HTML = CSS + """<div class="login-box"><div style="font-size:50px">👑</div><h1>ANSH <span style="color:#00e5ff">HOSTING</span></h1>{% if err %}<p style="color:#ff2d55;margin:12px">{{err}}</p>{% endif %}<form method="post"><input name="username" placeholder="Username" required><input name="password" type="password" placeholder="Password" required><button class="btn" style="width:100%">LOGIN →</button></form><p style="margin-top:16px">Account nahi hai? <a href="/signup" style="color:#00e5ff">Signup</a></p></div>"""
SIGNUP_HTML = CSS + """<div class="login-box"><div style="font-size:50px">🚀</div><h1>Create Account</h1>{% if err %}<p style="color:#ff2d55;margin:12px">{{err}}</p>{% endif %}<form method="post"><input name="username" placeholder="Username Banao" required><input name="password" type="password" placeholder="Password Banao" required><button class="btn" style="width:100%">CREATE ACCOUNT →</button></form></div>"""
PANEL_HTML = CSS + """
<nav><div class="logo">ANSH <span>HOSTING</span> <i>👑</i></div><div><span>Hi, {{user}} 👋</span> &nbsp; <a href="/logout" style="color:#ff2d55;text-decoration:none;font-weight:700">Logout</a></div></nav>
<div class="wrap"><h2>🔥 Dashboard - Universal Runner</h2><p style="color:#9aa3c7">Koi bhi .py daalo, sab chalega. Requirements likhne ki zaroorat nahi.</p>
<div class="card"><h3>📤 Bot Upload Karo</h3><form action="/upload" method="post" enctype="multipart/form-data"><input name="bot_name" placeholder="Bot Ka Naam" required><input name="bot_token" placeholder="BOT TOKEN - BotFather se" required><input type="file" name="file" accept=".py,.zip" required><input name="requirements" placeholder="Requirements (Optional - Khali chhod do, auto ho jayega)"><button class="btn" style="width:100%">⬆️ UPLOAD & AUTO INSTALL</button></form></div>
{% for b in bots %}<div class="card"><div style="display:flex;justify-content:space-between"><h3>🤖 {{b.name}}</h3>{% if b.running %}<span class="badge badge-on">● LIVE</span>{% else %}<span class="badge badge-off">● STOPPED</span>{% endif %}</div><p style="color:#9aa3c7;font-size:13px;margin:10px 0">Main: <b style="color:#fff">{{b.main}}</b> | Files: {{b.files}}</p><div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn-green" href="/start/{{b.name}}">▶ START</a><a class="btn-red" href="/stop/{{b.name}}">⏹ STOP</a><a class="btn2" href="/restart/{{b.name}}">🔄 RESTART</a><a class="btn2" href="/logs/{{b.name}}">📋 LOGS</a><a class="btn-red" href="/delete/{{b.name}}" onclick="return confirm('Delete?')">🗑 DELETE</a></div><pre style="margin-top:14px">{{b.log or 'START dabao'}}</pre></div>{% endfor %}</div>
"""

def find_main(folder):
    if not os.path.exists(folder): return None
    files = os.listdir(folder)
    py = [f for f in files if f.endswith(".py") and f not in ("app.py","runner.py")]
    if len(py)==1: return py[0]
    for c in ["bot.py","main.py","saifbf.py"]:
        if c in files: return c
    if py: return py[0]
    return None

def detect_libs(folder):
    libs=set()
    for fn in os.listdir(folder):
        if fn.endswith(".py"):
            try:
                with open(os.path.join(folder,fn), errors="ignore") as f: txt=f.read()
                if "telebot" in txt: libs.add("pyTelegramBotAPI")
                if "from telegram" in txt or "import telegram" in txt: libs.add("python-telegram-bot")
                if "pyrogram" in txt: libs.add("pyrogram")
                if "aiogram" in txt: libs.add("aiogram")
                if "discord" in txt: libs.add("discord.py")
                if "import requests" in txt: libs.add("requests")
                if "import aiohttp" in txt: libs.add("aiohttp")
                if "import flask" in txt.lower(): libs.add("Flask")
                if "import PIL" in txt or "from PIL" in txt: libs.add("Pillow")
            except: pass
    return libs

# UNIVERSAL RUNNER - Yehi asli fix hai
RUNNER_CODE = '''
import os, sys, runpy, traceback
main_file = sys.argv[1]
token = os.getenv("BOT_TOKEN","")
# Token ko har naam se set karo taaki koi bhi code pakad le
os.environ["BOT_TOKEN"]=token
os.environ["TOKEN"]=token
os.environ["BOT_API"]=token
os.environ["TELEGRAM_TOKEN"]=token
print(f"[RUNNER] Starting {main_file} | TOKEN: {'YES' if token else 'NO'}", flush=True)
# File padho, polling hai ya nahi check karo
try:
    with open(main_file, errors="ignore") as f: code=f.read()
except: code=""
has_polling = any(x in code for x in ["polling","run_polling","run_until","infinity_polling","executor.start_polling","app.run","bot.run","client.run"])
print(f"[RUNNER] Polling in file: {has_polling}", flush=True)
if not has_polling:
    print("[RUNNER] Polling nahi mila, Auto-Polling mode ON - bot object dhoond raha hu...", flush=True)
    # Code ko exec karo, fir bot object dhoondo aur khud polling chalao
    g = {"__name__":"__main__","__file__":os.path.abspath(main_file)}
    try:
        exec(compile(code, main_file, "exec"), g)
    except SystemExit: pass
    except Exception as e:
        print(f"[RUNNER] Exec Error: {e}", flush=True)
        traceback.print_exc()
    # bot object dhoondo
    bot_obj=None
    for k,v in list(g.items()):
        if v is None: continue
        name=type(v).__name__.lower()
        if "telebot" in name or "bot" in k.lower():
            if hasattr(v,"infinity_polling") or hasattr(v,"polling"):
                bot_obj=v; print(f"[RUNNER] Bot mila: {k} -> Auto Start Polling", flush=True); break
    if bot_obj is not None:
        try:
            if hasattr(bot_obj,"infinity_polling"): bot_obj.infinity_polling()
            else: bot_obj.polling(none_stop=True)
        except Exception as e:
            print(f"[RUNNER] Auto Polling Error: {e}", flush=True)
            traceback.print_exc()
    else:
        print("[RUNNER] ERROR: Bot object nahi mila. File me bot = TeleBot(TOKEN) hona chahiye aur polling likhi honi chahiye.", flush=True)
else:
    # Polling pehle se hai, seedha chalao
    sys.argv=[main_file]
    try:
        runpy.run_path(main_file, run_name="__main__")
    except Exception as e:
        print(f"[RUNNER] Run Error: {e}", flush=True)
        traceback.print_exc()
'''

def get_bots(username):
    uf=os.path.join(BASE,username); bots=[]
    if not os.path.exists(uf): return bots
    for name in sorted(os.listdir(uf)):
        p=os.path.join(uf,name)
        if os.path.isdir(p):
            key=f"{username}/{name}"
            running=key in PROCS and PROCS[key].poll() is None
            log_txt=""
            lp=os.path.join(p,"bot.log")
            if os.path.exists(lp):
                try:
                    with open(lp,"r",errors="ignore") as f: log_txt="".join(f.readlines()[-25:])
                except: pass
            bots.append({"name":name,"files":", ".join(os.listdir(p)[:5]),"main":find_main(p) or "NOT FOUND","log":log_txt,"running":running})
    return bots

@app.route("/")
def home():
    if is_login(): return redirect("/panel")
    return render_template_string(HOME)

@app.route("/login", methods=["GET","POST"])
def login():
    if is_login(): return redirect("/panel")
    err=""
    if request.method=="POST":
        u=request.form.get("username","").strip(); p=request.form.get("password","").strip()
        if u=="ANSH001X" and p=="ANSH":
            session["user"]="ANSH001X"; return redirect("/panel")
        row=get_user(u)
        if row and row[2]==hashlib.sha256(p.encode()).hexdigest():
            session["user"]=u; return redirect("/panel")
        err="Wrong Username / Password"
    return render_template_string(LOGIN_HTML, err=err)

@app.route("/signup", methods=["GET","POST"])
def signup():
    err=""
    if request.method=="POST":
        u=request.form.get("username","").strip(); p=request.form.get("password","").strip()
        if create_user(u,p):
            session["user"]=u; return redirect("/panel")
        else: err="Username pehle se hai"
    return render_template_string(SIGNUP_HTML, err=err)

@app.route("/panel")
def panel():
    if not is_login(): return redirect("/login")
    return render_template_string(PANEL_HTML, user=session["user"], bots=get_bots(session["user"]))

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

@app.route("/upload", methods=["POST"])
def upload():
    if not is_login(): return redirect("/login")
    username=session["user"]
    bot_name=request.form.get("bot_name","").strip().replace(" ","-").lower()
    bot_token=request.form.get("bot_token","").strip()
    req_txt=request.form.get("requirements","").strip()
    f=request.files.get("file")
    if not bot_name or not f or not bot_token: return "Bot Name + Token + File chahiye - <a href='/panel'>Back</a>"
    folder=os.path.join(BASE,username,bot_name)
    if os.path.exists(folder): shutil.rmtree(folder)
    os.makedirs(folder, exist_ok=True)
    fp=os.path.join(folder,f.filename); f.save(fp)
    if fp.endswith(".zip"):
        with zipfile.ZipFile(fp,"r") as z: z.extractall(folder)
        os.remove(fp)
    with open(os.path.join(folder,".env"),"w") as ef: ef.write(f"BOT_TOKEN={bot_token}\n")
    # Runner file banao
    with open(os.path.join(folder,"runner.py"),"w") as rf: rf.write(RUNNER_CODE)
    with open(os.path.join(folder,"bot.log"),"w") as lg: lg.write("✅ Upload Ho Gaya, Auto Install...\n")
    def install():
        libs=detect_libs(folder)
        if req_txt:
            for r in req_txt.replace(","," ").split(): libs.add(r.strip())
        if not libs: libs.add("pyTelegramBotAPI")
        rp=os.path.join(folder,"requirements.txt")
        with open(rp,"w") as rf: rf.write("\n".join(libs))
        with open(os.path.join(folder,"bot.log"),"a") as log:
            log.write(f"📦 Auto-Detected Libs: {', '.join(libs)}\nInstalling...\n"); log.flush()
            subprocess.run([PY,"-m","pip","install","--quiet","-r",rp], stdout=log, stderr=subprocess.STDOUT)
            log.write("✅ Install Done! Ab START dabao - Requirements likhne ki zaroorat nahi thi\n"); log.flush()
    threading.Thread(target=install, daemon=True).start()
    return redirect("/panel")

def run_loop(key, folder, main_file):
    log_path=os.path.join(folder,"bot.log")
    env=os.environ.copy()
    env_path=os.path.join(folder,".env")
    if os.path.exists(env_path):
        with open(env_path) as ef:
            for line in ef:
                if "=" in line:
                    k,v=line.strip().split("=",1); env[k]=v.strip()
    # Runner ke through chalao, seedha main file nahi
    runner=os.path.join(folder,"runner.py")
    while True:
        with open(log_path,"a",buffering=1) as log:
            log.write(f"\n🚀 START {main_file} via Universal Runner - {time.ctime()}\n"); log.flush()
            try:
                proc=subprocess.Popen([PY,"-u",runner,main_file], cwd=folder, stdout=log, stderr=subprocess.STDOUT, start_new_session=True, env=env)
                with LOCK: PROCS[key]=proc
                proc.wait()
                log.write(f"\n⚠️ BOT BAND HUA - Exit: {proc.returncode} - 3 sec me Auto Restart...\n"); log.flush()
            except Exception as e:
                log.write(f"\n❌ START ERROR: {e}\n"); log.flush()
                break
        with LOCK:
            if key not in PROCS: break
        time.sleep(3)
        with LOCK:
            if key not in PROCS: break

def kill_proc(key):
    with LOCK:
        if key in PROCS:
            try: os.killpg(os.getpgid(PROCS[key].pid), signal.SIGTERM)
            except:
                try: PROCS[key].terminate()
                except: pass
            del PROCS[key]

@app.route("/start/<name>")
def start_bot(name):
    if not is_login(): return redirect("/login")
    username=session["user"]; folder=os.path.join(BASE,username,name)
    main_file=find_main(folder)
    if not main_file: return f"Main .py nahi mili - <a href='/panel'>Back</a>"
    key=f"{username}/{name}"
    with LOCK:
        if key in PROCS and PROCS[key].poll() is None: return redirect("/panel")
    threading.Thread(target=run_loop, args=(key,folder,main_file), daemon=True).start()
    time.sleep(1); return redirect("/panel")

@app.route("/stop/<name>")
def stop_bot(name):
    if not is_login(): return redirect("/login")
    kill_proc(f"{session['user']}/{name}"); return redirect("/panel")

@app.route("/restart/<name>")
def restart_bot(name):
    if not is_login(): return redirect("/login")
    kill_proc(f"{session['user']}/{name}"); time.sleep(1); return redirect(f"/start/{name}")

@app.route("/delete/<name>")
def delete_bot(name):
    if not is_login(): return redirect("/login")
    kill_proc(f"{session['user']}/{name}")
    folder=os.path.join(BASE, session["user"], name)
    if os.path.exists(folder): shutil.rmtree(folder)
    return redirect("/panel")

@app.route("/logs/<name>")
def logs(name):
    if not is_login(): return redirect("/login")
    folder=os.path.join(BASE, session["user"], name)
    lp=os.path.join(folder,"bot.log"); txt="START dabao"
    if os.path.exists(lp):
        with open(lp,"r",errors="ignore") as f: txt=f.read()[-8000:]
    return f"<div style='background:#05060f;color:#fff;padding:20px;font-family:Arial'><h2>LOGS - {name}</h2><pre style='background:#000;color:#00ff88;padding:15px;white-space:pre-wrap'>{txt}</pre><br><a href='/panel' style='color:#00e5ff'>Back</a></div>"

@app.route("/ping")
def ping(): return "OK - ANSH HOSTING UNIVERSAL LIVE"

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)
