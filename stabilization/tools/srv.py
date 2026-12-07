"""Windows port of srv.sh: start the static server (8765, serving h/) and the Supabase stand-in (8766) if not running."""
import socket, subprocess, sys, time
ROOT = 'C:/Users/USER/Desktop/PCS'
def up(p):
    try: socket.create_connection(('127.0.0.1', p), 0.5).close(); return True
    except OSError: return False
F = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
if not up(8765): subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '--bind', '127.0.0.1'], cwd=ROOT + '/h', creationflags=F, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if not up(8766): subprocess.Popen([sys.executable, 'mocksb.py'], cwd=ROOT + '/tools', creationflags=F, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5); print('8765', up(8765), '8766', up(8766))
