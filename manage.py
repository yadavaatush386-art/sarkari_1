"""SarkariDhaga command line: init | createadmin | serve | sync | backup | restore | demo"""
import sys, os, getpass, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sd import config, db

def cmd_init(a):
    db.init()
    print("Database ready:", config.db_path())

def cmd_createadmin(a):
    db.init()
    name = a.username or input("Admin username: ").strip()
    pw = a.password or getpass.getpass("Admin password (min 8 characters): ")
    if len(pw) < 8 or len(name) < 3:
        print("Username must be 3+ characters and password 8+ characters."); sys.exit(1)
    c = db.connect()
    if c.execute("SELECT 1 FROM users WHERE username=? COLLATE NOCASE", (name,)).fetchone():
        c.execute("UPDATE users SET password_hash=?, role='super_admin', is_active=1 WHERE username=? COLLATE NOCASE", (db.hash_password(pw), name))
        print("Existing user updated to Super Admin.")
    else:
        c.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)", (name, db.hash_password(pw), "super_admin", db.now()))
        print("Super Admin created.")
    c.commit()

def cmd_serve(a):
    from wsgiref.simple_server import make_server, WSGIServer, WSGIRequestHandler
    from socketserver import ThreadingMixIn
    from sd import web, collector
    db.init()
    class S(ThreadingMixIn, WSGIServer):
        daemon_threads = True
    class H(WSGIRequestHandler):
        def log_message(self, *x):
            pass
    collector.start_scheduler()
    srv = make_server(a.host, a.port, web.app, server_class=S, handler_class=H)
    print(f"SarkariDhaga running at http://{a.host}:{a.port}  (press Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")

def cmd_sync(a):
    from sd import collector
    print(collector.run_sync("cli"))

def cmd_backup(a):
    from sd import admin
    d = a.out or os.path.join(config.BASE, "backups")
    os.makedirs(d, exist_ok=True)
    fp = os.path.join(d, "sarkaridhaga-backup-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".zip")
    open(fp, "wb").write(admin.make_backup_zip())
    print("Backup saved:", fp)

def cmd_restore(a):
    from sd import admin
    admin.restore_backup_zip(open(a.file, "rb").read())
    print("Restored from", a.file)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init").set_defaults(f=cmd_init)
    s = sp.add_parser("createadmin"); s.add_argument("--username"); s.add_argument("--password"); s.set_defaults(f=cmd_createadmin)
    s = sp.add_parser("serve"); s.add_argument("--host", default="127.0.0.1"); s.add_argument("--port", type=int, default=8000); s.set_defaults(f=cmd_serve)
    sp.add_parser("sync").set_defaults(f=cmd_sync)
    s = sp.add_parser("backup"); s.add_argument("--out"); s.set_defaults(f=cmd_backup)
    s = sp.add_parser("restore"); s.add_argument("file"); s.set_defaults(f=cmd_restore)
    a = p.parse_args()
    a.f(a)
