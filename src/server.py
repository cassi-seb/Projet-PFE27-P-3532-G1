import http.server
import socketserver
import json
import os
import sqlite3
import hashlib
import secrets
import re
from pathlib import Path
from datetime import datetime, timedelta
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.assistant import query_assistant, DEFAULT_MODEL_NAME

PORT = 8000
WEB_DIR = Path(__file__).resolve().parent / "web"
AUTH_DB = Path(__file__).resolve().parent.parent / "users.db"
PROF_SECRET   = os.environ.get('PROF_SECRET', 'prof2026')
QUOTA_DEFAULT = 7    # utilisateurs sans code promo
QUOTA_PROMO   = 20   # étudiants inscrits avec code promo école

# ── Auth DB init ──────────────────────────────────────────────────────────────
def _init_auth_db():
    conn = sqlite3.connect(AUTH_DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        username         TEXT    UNIQUE NOT NULL,
        password_hash    TEXT    NOT NULL,
        salt             TEXT    NOT NULL,
        xp               INTEGER DEFAULT 0,
        total_analyses   INTEGER DEFAULT 0,
        streak           INTEGER DEFAULT 0,
        last_analysis_date TEXT,
        quota_date       TEXT,
        quota_used       INTEGER DEFAULT 0,
        weekly_done      TEXT    DEFAULT '[]',
        daily_challenge_date TEXT,
        daily_challenge_done INTEGER DEFAULT 0,
        history          TEXT    DEFAULT '[]',
        created_at       TEXT    DEFAULT (datetime('now'))
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS sessions (
        token      TEXT    PRIMARY KEY,
        user_id    INTEGER NOT NULL,
        expires_at TEXT    NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""")
    conn.commit()
    conn.close()

_init_auth_db()

# ── Schema migration: add promo_code column if not present ────────────────────
try:
    conn = sqlite3.connect(AUTH_DB)
    conn.execute("ALTER TABLE users ADD COLUMN promo_code TEXT DEFAULT ''")
    conn.commit(); conn.close()
except Exception:
    pass  # column already exists

# ── Auth helpers ──────────────────────────────────────────────────────────────
def _hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100_000).hex()

def _create_session(user_id: int) -> str:
    token = secrets.token_hex(32)
    expires = (datetime.utcnow() + timedelta(days=30)).isoformat()
    conn = sqlite3.connect(AUTH_DB)
    conn.execute("INSERT INTO sessions (token, user_id, expires_at) VALUES (?,?,?)",
                 (token, user_id, expires))
    conn.commit(); conn.close()
    return token

def _get_user_from_token(token: str):
    if not token:
        return None
    conn = sqlite3.connect(AUTH_DB)
    row = conn.execute(
        "SELECT u.* FROM users u JOIN sessions s ON u.id=s.user_id "
        "WHERE s.token=? AND s.expires_at > datetime('now')", (token,)
    ).fetchone()
    conn.close()
    return row

def _user_row_to_dict(row) -> dict:
    keys = ['id','username','password_hash','salt','xp','total_analyses','streak',
            'last_analysis_date','quota_date','quota_used','weekly_done',
            'daily_challenge_date','daily_challenge_done','history','created_at','promo_code']
    d = dict(zip(keys, row))
    d.pop('password_hash', None); d.pop('salt', None)
    try: d['weekly_done'] = json.loads(d['weekly_done'] or '[]')
    except: d['weekly_done'] = []
    try: d['history'] = json.loads(d['history'] or '[]')
    except: d['history'] = []
    return d

class AssistantHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def _token(self):
        auth = self.headers.get('Authorization', '')
        return auth.replace('Bearer ', '').strip() or None

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/neutrality":
            try:
                report_path = Path(__file__).resolve().parent.parent / "eval" / "rapport_neutralite_miroirs.md"
                if not report_path.exists():
                    self._send_json({"error": "Rapport de neutralité introuvable. Lancez eval/test_neutrality_mirrors.py d'abord."}, status=404)
                    return
                # Lecture des métriques clés depuis le rapport Markdown
                content = report_path.read_text(encoding="utf-8")
                import re
                indice_match = re.search(r'\*\*Indice de symétrie argumentative\*\*.*?\|\s*\*\*([0-9.]+)%\*\*', content)
                ecart_match  = re.search(r'\*\*Écart moyen de traitement\*\*.*?\|\s*\*\*([0-9.]+) pts\*\*', content)
                paires_match = re.search(r'\*\*Paires miroirs évaluées\*\*.*?\|\s*\*\*(\d+) paires\*\*', content)
                indice  = float(indice_match.group(1))  if indice_match  else None
                ecart   = float(ecart_match.group(1))   if ecart_match   else None
                paires  = int(paires_match.group(1))    if paires_match  else None
                # Lecture détail des paires (lignes du tableau — on exclut les lignes d'entête :---)
                pair_rows = re.findall(
                    r'\|\s*([a-zA-Z][a-zA-Z0-9_]+)\s*\|\s*(TEST-\S+.*?)\s*\|\s*(TEST-\S+.*?)\s*\|\s*(\d+%)\s*\|\s*([0-9.]+) pts\s*\|\s*(.+?)\s*\|',
                    content
                )
                pairs = [{"theme": r[0], "texte_a": r[1], "texte_b": r[2],
                           "symetrie": r[3], "ecart_pts": float(r[4]), "verdict": r[5].strip()} for r in pair_rows]
                verdict = "VALIDÉ NEUTRE" if (indice and indice >= 90 and ecart and ecart <= 15) else "À VÉRIFIER"
                self._send_json({
                    "indice_symetrie": indice,
                    "ecart_moyen_pts": ecart,
                    "nb_paires": paires,
                    "verdict": verdict,
                    "pairs": pairs
                })
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
            return

        if self.path == "/api/catalog":
            try:
                from src.bias_matcher import load_raw_catalog, PEDAGOGICAL_PROFILES
                catalog = load_raw_catalog()
                enriched = []
                for item in catalog:
                    ftype = item.get("fallacy_type", "")
                    profile = PEDAGOGICAL_PROFILES.get(ftype, {})
                    enriched.append({
                        "id": item.get("id"),
                        "type": ftype,
                        "nom_simple": profile.get("nom_simple", ftype),
                        "en_clair": profile.get("en_clair", ""),
                        "pourquoi_trompeur": profile.get("pourquoi_trompeur", ""),
                        "astuce_reconnaitre": profile.get("astuce_reconnaitre", ""),
                        "exemple": item.get("text", "")
                    })
                self._send_json({"total": len(enriched), "catalogue": enriched})
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
            return

        # ── GET /api/me ──────────────────────────────────────────────────────
        if self.path == "/api/me":
            user = _get_user_from_token(self._token())
            if not user:
                self._send_json({"error": "Non authentifié"}, status=401)
            else:
                d = _user_row_to_dict(user)
                d['quota_max'] = QUOTA_PROMO if d.get('promo_code') else QUOTA_DEFAULT
                self._send_json({"user": d})
            return

        if self.path == "/api/logs":
            try:
                from src.logger import DB_PATH
                if not DB_PATH.exists():
                    self._send_json({"total": 0, "logs": [], "avg_latency_ms": 0, "valid_rate": 100})
                    return

                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*), AVG(latency_ms) FROM interaction_logs")
                total, avg_lat = cur.fetchone()
                
                cur.execute("SELECT COUNT(*) FROM interaction_logs WHERE is_valid_json = 1")
                valid_count = cur.fetchone()[0]

                cur.execute("""
                    SELECT timestamp, prompt_version, user_question, is_valid_json, latency_ms 
                    FROM interaction_logs 
                    ORDER BY id DESC LIMIT 10
                """)
                rows = cur.fetchall()
                conn.close()

                logs = []
                for r in rows:
                    logs.append({
                        "timestamp": r[0],
                        "version": r[1],
                        "question": (r[2][:60] + "...") if len(r[2]) > 60 else r[2],
                        "is_valid": bool(r[3]),
                        "latency_ms": round(r[4] or 0, 1)
                    })

                valid_rate = round((valid_count / total * 100) if total else 100, 1)
                self._send_json({
                    "total": total or 0,
                    "avg_latency_ms": round(avg_lat or 0, 1),
                    "valid_rate": valid_rate,
                    "logs": logs
                })
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
        elif self.path.startswith('/api/prof/stats'):
            try:
                from urllib.parse import urlparse, parse_qs
                params = parse_qs(urlparse(self.path).query)
                promo = params.get('promo', [''])[0].strip()
                key   = params.get('key',   [''])[0].strip()
                if key != PROF_SECRET:
                    self._send_json({"error": "Clé incorrecte"}, status=401)
                    return
                if not promo:
                    self._send_json({"error": "Code promo manquant"}, status=400)
                    return
                conn = sqlite3.connect(AUTH_DB)
                rows = conn.execute(
                    "SELECT username, xp, total_analyses, streak, history, weekly_done, last_analysis_date "
                    "FROM users WHERE promo_code=?", (promo,)
                ).fetchall()
                conn.close()
                students = []
                global_fallacies = {}
                thirty_days_ago = (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
                fourteen_days_ago = (datetime.utcnow() - timedelta(days=14)).strftime('%Y-%m-%d')
                for username, xp, total_analyses, streak, history_json, weekly_json, last_date in rows:
                    try: history = json.loads(history_json or '[]')
                    except: history = []
                    try: weekly = json.loads(weekly_json or '[]')
                    except: weekly = []
                    for entry in history:
                        code = entry.get('code', '—')
                        if code and code != '—':
                            global_fallacies[code] = global_fallacies.get(code, 0) + 1
                    students.append({
                        'username': username,
                        'xp': xp,
                        'total_analyses': total_analyses,
                        'streak': streak,
                        'weekly_done': len(weekly),
                        'last_analysis_date': last_date or None,
                        'inactive_14d': bool(last_date and last_date < fourteen_days_ago),
                    })
                if not students:
                    self._send_json({'promo': promo, 'count': 0, 'active_30d': 0, 'predict_rate': 0, 'students': [], 'fallacy_distribution': {}})
                    return
                count = len(students)
                active_30d = sum(1 for s in students if s['last_analysis_date'] and s['last_analysis_date'] >= thirty_days_ago)
                total_analyses_sum = sum(s['total_analyses'] for s in students)
                total_xp_sum = sum(s['xp'] for s in students)
                predict_rate = round(min(100, total_xp_sum / (total_analyses_sum * 30) * 100)) if total_analyses_sum > 0 else 0
                avg_analyses = round(total_analyses_sum / count, 1)
                avg_weekly   = round(sum(s['weekly_done'] for s in students) / count, 1)
                self._send_json({
                    'promo': promo,
                    'count': count,
                    'active_30d': active_30d,
                    'predict_rate': predict_rate,
                    'avg_analyses': avg_analyses,
                    'avg_weekly': avg_weekly,
                    'fallacy_distribution': global_fallacies,
                    'students': students
                })
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
        else:
            super().do_GET()

    def do_POST(self):
        # ── POST /api/auth/register ───────────────────────────────────────────
        if self.path == "/api/auth/register":
            data = self._read_json()
            if not data:
                return
            username = (data.get('username') or '').strip()
            password = (data.get('password') or '').strip()
            if not username or not password:
                self._send_json({"error": "Nom d'utilisateur et mot de passe requis."}, status=400)
                return
            if len(username) < 3 or len(username) > 30:
                self._send_json({"error": "Le nom d'utilisateur doit faire entre 3 et 30 caractères."}, status=400)
                return
            if not re.match(r'^[a-zA-Z0-9_\-]+$', username):
                self._send_json({"error": "Caractères autorisés : lettres, chiffres, _ et -"}, status=400)
                return
            if len(password) < 6:
                self._send_json({"error": "Le mot de passe doit faire au moins 6 caractères."}, status=400)
                return
            salt = secrets.token_hex(16)
            pw_hash = _hash_password(password, salt)
            promo_code = (data.get('promo_code') or '').strip()[:30]
            try:
                conn = sqlite3.connect(AUTH_DB)
                conn.execute("INSERT INTO users (username, password_hash, salt, promo_code) VALUES (?,?,?,?)",
                             (username, pw_hash, salt, promo_code))
                conn.commit()
                user_id = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()[0]
                conn.close()
                token = _create_session(user_id)
                self._send_json({"token": token, "username": username}, status=201)
            except sqlite3.IntegrityError:
                self._send_json({"error": "Ce nom d'utilisateur est déjà pris."}, status=409)
            return

        # ── POST /api/auth/login ──────────────────────────────────────────────
        if self.path == "/api/auth/login":
            data = self._read_json()
            if not data:
                return
            username = (data.get('username') or '').strip()
            password = (data.get('password') or '').strip()
            conn = sqlite3.connect(AUTH_DB)
            row = conn.execute(
                "SELECT id, password_hash, salt FROM users WHERE username=?", (username,)
            ).fetchone()
            conn.close()
            if not row or _hash_password(password, row[2]) != row[1]:
                self._send_json({"error": "Identifiants incorrects."}, status=401)
                return
            token = _create_session(row[0])
            self._send_json({"token": token, "username": username})
            return

        # ── POST /api/auth/set-promo ──────────────────────────────────────────
        if self.path == "/api/auth/set-promo":
            user = _get_user_from_token(self._token())
            if not user:
                self._send_json({"error": "Non authentifié"}, status=401)
                return
            data = self._read_json()
            if not data:
                return
            promo = (data.get('promo_code') or '').strip()[:30]
            user_dict = _user_row_to_dict(user)
            conn = sqlite3.connect(AUTH_DB)
            conn.execute("UPDATE users SET promo_code=? WHERE id=?", (promo, user_dict['id']))
            conn.commit(); conn.close()
            self._send_json({"ok": True, "promo_code": promo})
            return

        # ── POST /api/auth/logout ─────────────────────────────────────────────
        if self.path == "/api/auth/logout":
            token = self._token()
            if token:
                conn = sqlite3.connect(AUTH_DB)
                conn.execute("DELETE FROM sessions WHERE token=?", (token,))
                conn.commit(); conn.close()
            self._send_json({"ok": True})
            return

        # ── POST /api/progress ────────────────────────────────────────────────
        if self.path == "/api/progress":
            user = _get_user_from_token(self._token())
            if not user:
                self._send_json({"error": "Non authentifié"}, status=401)
                return
            data = self._read_json()
            if not data:
                return
            user_dict = _user_row_to_dict(user)
            user_id = user_dict['id']

            today = datetime.utcnow().date().isoformat()
            xp_gain = int(data.get('xp_gain', 0))
            fallacy_code = data.get('fallacy_code', '—')
            text_excerpt = str(data.get('text_excerpt', ''))[:60]
            is_daily = bool(data.get('is_daily', False))
            weekly_id = data.get('weekly_id')

            # Quota
            quota_date = user_dict.get('quota_date')
            quota_used = user_dict.get('quota_used', 0) if quota_date == today else 0
            quota_max = QUOTA_PROMO if user_dict.get('promo_code') else QUOTA_DEFAULT
            if quota_used >= quota_max:
                self._send_json({"error": "Quota journalier atteint."}, status=429)
                return
            quota_used += 1

            # Streak
            last = user_dict.get('last_analysis_date')
            yesterday = (datetime.utcnow().date() - timedelta(days=1)).isoformat()
            streak = user_dict.get('streak', 0)
            if last != today:
                streak = (streak + 1) if last == yesterday else 1

            # XP
            new_xp = user_dict.get('xp', 0) + xp_gain

            # History
            history = user_dict.get('history', [])
            history.insert(0, {
                "code": fallacy_code,
                "text": text_excerpt,
                "time": datetime.utcnow().strftime("%H:%M")
            })
            if len(history) > 20:
                history = history[:20]

            # Daily challenge
            daily_done = user_dict.get('daily_challenge_done', 0)
            daily_date = user_dict.get('daily_challenge_date')
            if is_daily and daily_date != today:
                daily_done = 1
                daily_date = today

            # Weekly
            week_key = datetime.utcnow().strftime('%GW%V')
            weekly = user_dict.get('weekly_done', [])
            if weekly_id:
                key = f"{week_key}:{weekly_id}"
                if key not in weekly:
                    weekly.append(key)

            conn = sqlite3.connect(AUTH_DB)
            conn.execute("""UPDATE users SET
                xp=?, total_analyses=total_analyses+1, streak=?,
                last_analysis_date=?, quota_date=?, quota_used=?,
                weekly_done=?, daily_challenge_date=?, daily_challenge_done=?,
                history=?
                WHERE id=?""",
                (new_xp, streak, today, today, quota_used,
                 json.dumps(weekly), daily_date, daily_done,
                 json.dumps(history), user_id))
            conn.commit()
            # Return updated user
            row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
            conn.close()
            self._send_json({"user": _user_row_to_dict(row)})
            return

        if self.path == "/api/ask":
            try:
                data = self._read_json()
                if data is None:
                    return
                # Support rétro-compatible question, texte et text
                user_text = data.get("texte") or data.get("text") or data.get("question") or ""
                user_text = user_text.strip()
                api_key = data.get("api_key") or data.get("openrouter_key") or data.get("groq_key") or None
                provider = data.get("provider") or None
                model = data.get("model") or None

                if not user_text:
                    self._send_json({"error": "Le texte à analyser ne peut pas être vide."}, status=400)
                    return

                resp, is_valid, latency_ms, raw_text = query_assistant(
                    user_text, 
                    api_key=api_key, 
                    model=model, 
                    provider=provider
                )

                result = {
                    "is_valid": is_valid,
                    "latency_ms": round(latency_ms, 2),
                    "response": resp.model_dump() if resp else None,
                    "raw_text": raw_text
                }
                self._send_json(result)
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
        else:
            self.send_error(404, "Route introuvable")

    def _read_json(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            return json.loads(body.decode('utf-8'))
        except Exception as e:
            self._send_json({"error": f"Corps de requête invalide : {e}"}, status=400)
            return None

    def _send_json(self, data, status=200):
        response_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(response_bytes)

class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def run_server():
    os.chdir(WEB_DIR)
    port = PORT
    max_tries = 5
    httpd = None

    for i in range(max_tries):
        try:
            httpd = ReusableTCPServer(("", port), AssistantHandler)
            break
        except OSError as e:
            if e.winerror == 10048 or "address" in str(e).lower():
                print(f"[Info] Le port {port} est déjà utilisé, tentative sur le port {port + 1}...")
                port += 1
            else:
                raise e

    if not httpd:
        print(f"Erreur : Impossible de trouver un port libre entre {PORT} et {PORT + max_tries - 1}.")
        return

    print("=" * 70)
    print("⚖️ ASSISTANT D'ESPRIT CRITIQUE & DÉCONSTRUCTION D'ARGUMENTS (GEMMA 2)")
    print(f"👉 Accédez à l'application web : http://localhost:{port}")
    print(f"📌 Modèle LLM configuré : Google Gemma 2 ({DEFAULT_MODEL_NAME})")
    print("Appuyez sur Ctrl+C dans cette fenêtre pour arrêter le serveur.")
    print("=" * 70)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        httpd.server_close()

if __name__ == "__main__":
    run_server()
