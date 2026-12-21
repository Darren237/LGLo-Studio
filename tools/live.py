"""Interactive execution. Only the worker that starts a process owns its pipes."""
import os
import queue
import secrets
import subprocess
import threading
import time

sessions = {}
lock = threading.Lock()
LIMIT = 128 * 1024


def control(data):
    key = data.get("session")
    value = data.get("value")
    if not isinstance(key, str):
        raise ValueError("Session absente.")
    with lock:
        commands = sessions.get(key)
        if commands is None:
            raise ValueError("Session terminée.")
        if data.get("stop") is True:
            commands.put(None)
        elif isinstance(value, str) and len(value.encode()) <= 512 and len(value.split()) == 1:
            commands.put(value.strip())
        else:
            raise ValueError("Saisissez une seule valeur.")
    return {"ok": True}


def execute(exe, emit, seconds=5, idle=90):
    key = secrets.token_hex(20)
    commands = queue.SimpleQueue()
    chunks = queue.Queue(maxsize=40)
    proc = subprocess.Popen([str(exe)], cwd=exe.parent, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            env={**os.environ, "LGLO_INTERACTIVE": "1"})
    done = threading.Event()

    def drain():
        while not done.is_set():
            part = proc.stdout.read1(4096)
            while not done.is_set():
                try:
                    chunks.put(part, timeout=.1)
                    break
                except queue.Full:
                    continue
            if not part:
                break

    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    with lock:
        sessions[key] = commands
    waiting = False
    total = 0
    remaining = seconds
    last = sent = time.monotonic()
    pending = bytearray()
    error = ""
    try:
        emit({"session": key})
        while True:
            now = time.monotonic()
            if not waiting:
                remaining -= now - last
            last = now
            if remaining <= 0 or (waiting and now >= deadline):
                error = "Délai de saisie dépassé." if waiting else "Durée d’exécution dépassée."
                break
            if not commands.empty():
                command = commands.get()
                if command is None:
                    error = "Arrêt demandé."
                    break
                if waiting:
                    proc.stdin.write((command + "\n").encode())
                    proc.stdin.flush()
                    waiting = False
            prompt = False
            try:
                part = chunks.get(timeout=.05)
                if not part:
                    break
                if b"\x1e" in part:
                    prompt = True
                    waiting = True
                    deadline = time.monotonic() + idle
                    part = part.replace(b"\x1e", b"")
                pending.extend(part[:LIMIT-total])
                total += len(part)
                if total > LIMIT:
                    error = "Programme interrompu après 128 Kio de sortie."
                    break
            except queue.Empty:
                pass
            if prompt or now-sent >= (.15 if pending else 1):
                packet = {"append":pending.decode("utf8","replace")}
                if prompt:
                    packet["waiting"] = True
                emit(packet)
                pending.clear()
                sent = time.monotonic()
    finally:
        with lock:
            sessions.pop(key, None)
        done.set()
        if proc.poll() is None and error:
            proc.kill()
        try:
            proc.wait(timeout=.25)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        reader.join()
        proc.stdout.close()
        proc.stdin.close()
    return {"append":pending.decode("utf8","replace"), "exit":proc.returncode,
            "error":error, "waiting":False, "session":""}
