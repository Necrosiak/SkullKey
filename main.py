import asyncio
import os
import json
import re
import secrets
import subprocess
import sys
import time

from aiohttp import web
import shlex
import decky_plugin
import zipfile
import shutil
import aiohttp
import os
import concurrent.futures

# Decky registers its OWN `updater` module in sys.modules → a plain
# `import updater` returns Decky's (without is_autoupdate_enabled) instead of
# ours, silently breaking auto-update after a Decky update. Load our file
# explicitly by path, under a unique name, to avoid the collision.
import importlib.util as _ilu
_uspec = _ilu.spec_from_file_location(
    "skullkey_updater", os.path.join(os.path.dirname(os.path.abspath(__file__)), "updater.py")
)
updater = _ilu.module_from_spec(_uspec)
_uspec.loader.exec_module(updater)

_easpec = _ilu.spec_from_file_location(
    "skullkey_ea_browser", os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "skullkey_ea_browser.py")
)
_ea_browser = _ilu.module_from_spec(_easpec)
_easpec.loader.exec_module(_ea_browser)

# Xbox sign-in (Steam browser) imports its sibling modules from scripts/.
_scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
if _scripts_dir not in sys.path:
    sys.path.append(_scripts_dir)
_xbspec = _ilu.spec_from_file_location("skullkey_xbox_login", os.path.join(_scripts_dir, "xbox_login.py"))
_xbox_login = _ilu.module_from_spec(_xbspec)
_xbspec.loader.exec_module(_xbox_login)
_xkspec = _ilu.spec_from_file_location("skullkey_xbox_keyring", os.path.join(_scripts_dir, "xbox_keyring.py"))
_xbox_keyring = _ilu.module_from_spec(_xkspec)
_xkspec.loader.exec_module(_xbox_keyring)


# Background tasks started by _main, kept here for two reasons: asyncio only
# holds a weak reference to a running task, so one with no reference left can be
# collected mid-flight, and _unload needs to know which tasks are *ours* rather
# than cancelling everything the loop happens to be running.
_bg_tasks: set = set()


def _spawn(coro):
    task = asyncio.create_task(coro)
    _bg_tasks.add(task)
    task.add_done_callback(_bg_tasks.discard)
    return task


# How many release checks, and how long between two. The check runs a few
# seconds after the backend, which is often BEFORE the network is reachable:
# the logs on the test machine show three boots out of four dying on
# "Temporary failure in name resolution". Nothing retried, so the plugin stayed
# on its version until the next boot — which failed the same way.
UPDATE_CHECK_TRIES = 10
UPDATE_CHECK_DELAY_S = 30


async def _recheck(updater):
    """`updater.check()`, retried for as long as it is the network that is missing."""
    from asyncio import sleep as _sleep
    info = await updater.check()
    for _ in range(UPDATE_CHECK_TRIES - 1):
        if not info.get("error"):
            break
        await _sleep(UPDATE_CHECK_DELAY_S)
        info = await updater.check()
    return info


async def _auto_update_check():
    """Silent release-based auto-update, a little after startup so the plugin
    is fully usable first. Module-level (no `self`) because decky's dispatch
    doesn't bind an instance to a task spawned from inside _main."""
    try:
        await asyncio.sleep(20)
        if not updater.is_autoupdate_enabled():
            return
        info = await _recheck(updater)
        if not info.get("update_available"):
            return
        decky_plugin.logger.info(
            f"[updater] {info['latest']} available (have {info['current']}); applying"
        )
        # apply() returns a dict: {"ok": False, "error": …} is always truthy,
        # so a failure used to pass for a success and the loader was restarted
        # anyway — on a loop, since the installed version had not changed.
        # Read the field, not the truthiness of the dict.
        # We apply it OURSELVES. The plugin directory is root-owned, but every
        # file inside it belongs to us (except plugin.json) — measured on
        # 2026-09-13: overwriting an existing file works, creating an entry does
        # not. The updater now sorts that out BEFORE writing anything.
        #
        # ⛔ Do NOT delegate to `utilities/install_plugin`: that is the Decky
        # Store route, and it reports the install to plugins.deckbrew.xyz. Our
        # plugins are not there → 404 → the rest never runs: files written,
        # plugin never reloaded, and a frozen modal across the Steam UI.
        # Measured here on 2026-09-13.
        global _PENDING_UPDATE
        res = await updater.apply()
        if res.get("ok"):
            # ⛔ Never restart plugin_loader from here: it stops EVERY plugin, and
            # a BoneCast live or a Steamcord call with them. We do not reload
            # ourselves either, a game may be downloading: the frontend says the
            # update becomes active at the next Steam start.
            decky_plugin.logger.info(f"[updater] {info['latest']} written to disk; "
                "active at next Steam start")
            _PENDING_UPDATE = {"version": info["latest"], "reload": True}
            return
        # Failed: say so, instead of leaving someone on a stale version without
        # knowing it. The frontend does the telling — it is the only side that
        # can raise a notification.
        decky_plugin.logger.error(
            f"[updater] update aborted: {res.get('error', 'unknown reason')}"
        )
        _PENDING_UPDATE = {"version": info["latest"], "error": res.get("error", "")}
    except Exception as e:
        decky_plugin.logger.error(f"[updater] auto-check error: {e}")


# Parked by _auto_update_check, taken by the frontend: update installed, or failed.
_PENDING_UPDATE = None


async def _ensure_deps():
    """Boot-time self-heal: install any MISSING GOG/Amazon store deps (small,
    self-contained venvs) so a fresh machine is ready without the user pressing
    "Install dependencies". Detached from Helper.lock so a first-run install
    never blocks the UI; the presence check is a cheap `test -x`, so on every
    later boot this is a quick no-op. Epic's heavier flatpak deps stay manual."""
    try:
        await asyncio.sleep(30)  # let the plugin finish coming up first
        log_path = os.path.join(decky_plugin.DECKY_PLUGIN_LOG_DIR, "ensure_deps.log")
        with open(log_path, "a") as log:
            proc = await asyncio.create_subprocess_shell(
                "./scripts/install_deps.sh ensure",
                stdout=log,
                stderr=log,
                stdin=asyncio.subprocess.DEVNULL,
                cwd=Helper.working_directory,
                env=Helper.get_environment(),
                start_new_session=True,
            )
            await proc.wait()
        if proc.returncode == 0:
            decky_plugin.logger.info("[deps] ensure finished successfully")
        else:
            decky_plugin.logger.error(
                f"[deps] ensure failed with exit code {proc.returncode}; "
                f"see {log_path}"
            )
    except Exception as e:
        decky_plugin.logger.error(f"[deps] ensure error: {e}")


async def _resume_downloads():
    """Boot-time resume: respawn miHoYo install workers that a reboot/crash
    interrupted mid-download. The worker restarts from the already-finished
    segments and the idempotence guard makes this a no-op for completed
    installs, so it is always safe."""
    try:
        await asyncio.sleep(35)  # let the plugin finish coming up first
        log_path = os.path.join(decky_plugin.DECKY_PLUGIN_LOG_DIR,
                                "resume_downloads.log")
        with open(log_path, "a") as log:
            proc = await asyncio.create_subprocess_shell(
                "python3 ./scripts/Extensions/MiHoYo/mihoyo.py resume-pending",
                stdout=log,
                stderr=log,
                stdin=asyncio.subprocess.DEVNULL,
                cwd=Helper.working_directory,
                env=Helper.get_environment(),
                start_new_session=True,
            )
            await proc.wait()
        decky_plugin.logger.info("[resume] pending-downloads check finished")
    except Exception as e:
        decky_plugin.logger.error(f"[resume] error: {e}")


async def _remount_watch():
    """A drive can come back at another mount point (Steam's automount and
    Bazzite's race at boot): move stored install folders to where it is now,
    at start-up and whenever the mounted drives change."""
    seen = None
    while True:
        try:
            with open("/proc/mounts") as f:
                current = sorted(l.split()[1] for l in f if l.split()[1].startswith(("/run/media/", "/media/", "/mnt/", "/var/mnt/")))
            if current != seen:
                seen = current
                proc = await asyncio.create_subprocess_exec(
                    "python3", "./scripts/remount.py",
                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                    stdin=asyncio.subprocess.DEVNULL, cwd=Helper.working_directory,
                    env=Helper.get_environment())
                out, err = await proc.communicate()
                moved = out.decode(errors="replace").strip()
                if moved and moved != "{}":
                    decky_plugin.logger.info(f"[remount] drive moved: {moved}")
                elif proc.returncode:
                    decky_plugin.logger.warning(f"[remount] {err.decode(errors='replace')[-300:]}")
        except Exception as e:
            decky_plugin.logger.warning(f"[remount] {e!r}")
        await asyncio.sleep(20)


async def _games_autoupdate():
    """Unattended game updates for every store, at most once a day, without
    the user ever opening the plugin UI. The orchestrator
    (scripts/autoupdate_games.py) does per-store detection and dispatches the
    same Update actions the UI uses."""
    stamp_path = os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR,
                              "autoupdate_games.json")
    try:
        await asyncio.sleep(180)  # after boot tasks (deps/resume/update)
        while True:
            last = 0
            try:
                with open(stamp_path) as f:
                    last = json.load(f).get("last", 0)
            except Exception:
                pass
            if time.time() - last >= 86400:
                log_path = os.path.join(decky_plugin.DECKY_PLUGIN_LOG_DIR,
                                        "autoupdate_games.log")
                with open(log_path, "a") as log:
                    proc = await asyncio.create_subprocess_shell(
                        "python3 ./scripts/autoupdate_games.py",
                        stdout=log,
                        stderr=log,
                        stdin=asyncio.subprocess.DEVNULL,
                        cwd=Helper.working_directory,
                        env=Helper.get_environment(),
                        start_new_session=True,
                    )
                    await proc.wait()
                with open(stamp_path, "w") as f:
                    json.dump({"last": time.time()}, f)
                decky_plugin.logger.info("[gamesupd] daily run finished")
            await asyncio.sleep(6 * 3600)  # re-check a few times a day
    except Exception as e:
        decky_plugin.logger.error(f"[gamesupd] error: {e}")


_SECRET_WORD = re.compile(r"login|auth|register|passw|token|secret", re.I)
_SECRET_VALUE = re.compile(
    r"""((?:code|token|passw(?:or)?d|secret|cookie|authorization\w*)["']?\s*[=:]\s*["']?)[^\s"'&,}]+""", re.I)


def _redact(text):
    """What may be written to the log (#17). Players share their logs, and a
    sign-in passes its code as an argument: everything after a word about
    signing in is hidden, and so is the value of any code, token or password."""
    words = str(text).split(" ")
    for i, word in enumerate(words[:-1]):
        if _SECRET_WORD.search(word):
            words = words[:i + 1] + ["[hidden]"]
            break
    return _SECRET_VALUE.sub(r"\1[hidden]", " ".join(words))


class Helper:
    websocket_port = 8765
    # Any page open on this machine can reach a local port (#17): only the
    # Steam interface, holding this session's key, may use ours.
    websocket_token = secrets.token_urlsafe(32)
    WS_ORIGIN = "https://steamloopback.host"
    action_cache = {}
    working_directory = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR

    ws_loop = None
    app = None
    site = None
    runner = None
    wsServerIsRunning = False

    verbose = False

    lock = asyncio.Lock()

    @staticmethod
    async def pyexec_subprocess(
        cmd: str,
        input: str = "",
        unprivilege: bool = False,
        env=None,
        websocket=None,
        stream_output: bool = False,
        app_id="",
        game_id="",
    ):
        decky_plugin.logger.info(f"creating lock")
        async with Helper.lock:
            try:
                decky_plugin.logger.info(f"inside lock")
                if unprivilege:
                    cmd = f"sudo -u {decky_plugin.DECKY_USER} {cmd}"
                shown = _redact(cmd)
                decky_plugin.logger.info(f"running cmd: {shown}")
                if env is None:
                    env = Helper.get_environment()
                    env["APP_ID"] = app_id
                    env["SteamOverlayGameId"] = game_id
                    env["SteamGameId"] = game_id
                proc = await asyncio.create_subprocess_shell(
                    cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    stdin=asyncio.subprocess.PIPE,
                    shell=True,
                    env=env,
                    cwd=Helper.working_directory,
                    start_new_session=True,
                )
                if stream_output:

                    async def read_stream(stream, stream_type):
                        while True:
                            line = await stream.readline()
                            if line:
                                line = line.decode()
                                if stream_output:
                                    await websocket.send_str(
                                        json.dumps(
                                            {
                                                "status": "open",
                                                "data": line,
                                                "type": stream_type,
                                            }
                                        )
                                    )
                            else:
                                break

                    await asyncio.gather(
                        read_stream(proc.stdout, "stdout"),
                        read_stream(proc.stderr, "stderr"),
                    )
                    await proc.wait()
                    await websocket.send_str(
                        json.dumps({"status": "closed", "data": ""})
                    )
                    return {"returncode": proc.returncode}
                else:
                    try:
                        stdout, stderr = await proc.communicate(input.encode())
                        stdout = stdout.decode()
                        stderr = stderr.decode()
                        if Helper.verbose and "[hidden]" not in shown:
                            decky_plugin.logger.info(
                                f"Returncode: {proc.returncode}\nSTDOUT: {_redact(stdout[:300])}\n"
                                f"STDERR: {_redact(stderr[:300])}"
                            )
                        return {
                            "returncode": proc.returncode,
                            "stdout": stdout,
                            "stderr": stderr,
                        }
                    finally:
                        # Ensure process is terminated and cleaned up
                        if proc.returncode is None:
                            try:
                                proc.terminate()
                                await asyncio.wait_for(proc.wait(), timeout=5.0)
                            except asyncio.TimeoutError:
                                proc.kill()
                                await proc.wait()
                            except Exception:
                                pass

            except Exception as e:
                decky_plugin.logger.error(f"Error in pyexec_subprocess: {e}")
                # Clean up process on error
                try:
                    if "proc" in locals() and proc.returncode is None:
                        proc.terminate()
                        await asyncio.wait_for(proc.wait(), timeout=5.0)
                except Exception:
                    if "proc" in locals():
                        try:
                            proc.kill()
                            await proc.wait()
                        except Exception:
                            pass
                return None

    @staticmethod
    def get_environment(platform=""):
        env = {
            "DECKY_HOME": decky_plugin.DECKY_HOME,
            "DECKY_PLUGIN_DIR": decky_plugin.DECKY_PLUGIN_DIR,
            "DECKY_PLUGIN_LOG_DIR": decky_plugin.DECKY_PLUGIN_LOG_DIR,
            "DECKY_PLUGIN_NAME": "skullkey",
            "DECKY_PLUGIN_RUNTIME_DIR": decky_plugin.DECKY_PLUGIN_RUNTIME_DIR,
            "DECKY_PLUGIN_SETTINGS_DIR": decky_plugin.DECKY_PLUGIN_SETTINGS_DIR,
            "WORKING_DIR": Helper.working_directory,
            "CONTENT_SERVER": "http://localhost:1337/plugins",
            "DECKY_USER_HOME": decky_plugin.DECKY_USER_HOME,
            "HOME": os.path.abspath(decky_plugin.DECKY_USER_HOME),
            "PLATFORM": platform,
        }
        # Drive picked in the install dialog, only for the Download action
        # that follows it (see execute_action).
        if Helper.active_install_root:
            env["SK_INSTALL_ROOT"] = Helper.active_install_root
        return env

    pending_install_root = ""
    active_install_root = ""

    @staticmethod
    async def call_script(cmd: str, *args, input_data="", app_id="", game_id=""):
        try:
            encoded_args = [shlex.quote(arg) for arg in args]
            cmd = f"{cmd} {' '.join(encoded_args)}"
            shown = _redact(cmd)
            decky_plugin.logger.info(f"call_script: {shown} (input: {len(input_data or '')} characters)")

            res = await Helper.pyexec_subprocess(
                cmd, input_data, app_id=app_id, game_id=game_id
            )
            if Helper.verbose and "[hidden]" not in shown:
                decky_plugin.logger.info(f"call_script result: {_redact(res['stdout'][:100])}")
            return res["stdout"]
        except Exception as e:
            decky_plugin.logger.error(f"Error in call_script: {e}")
            return None

    @staticmethod
    def get_action(actionSet, actionName):
        result = None
        if set := Helper.action_cache.get(actionSet):
            for action in set:
                if action["Id"] == actionName:
                    result = action
        if not result:
            file_path = os.path.join(Helper.working_directory, f"{actionSet}.json")
            if not os.path.exists(file_path):
                file_path = os.path.join(
                    decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, ".cache", f"{actionSet}.json"
                )

            if os.path.exists(file_path):
                with open(file_path) as f:
                    data = json.load(f)
                    for action in data:
                        if action["Id"] == actionName:
                            result = action
        if not result:
            # A game page opened straight from the Steam library after a
            # plugin reload: its tab was never opened, so load the set.
            actions = Helper.load_static_action_set(actionSet)
            if actions:
                Helper.action_cache[actionSet] = actions
                result = next((a for a in actions if a.get("Id") == actionName), None)
        return result

    @staticmethod
    def load_static_action_set(actionSet):
        """XboxActions -> get-json.py xbox-actions (the static.json key);
        MainMenu -> main-menu-actions."""
        if actionSet == "MainMenu":
            key = "main-menu-actions"
        elif actionSet.endswith("Actions") and actionSet[:-7].isalnum():
            key = actionSet[:-7].lower() + "-actions"
        else:
            return None
        try:
            # Decky is a PyInstaller binary: its LD_LIBRARY_PATH breaks the
            # system Python, so run it with the original library path.
            env = dict(os.environ)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            out = subprocess.run(["/usr/bin/python3", os.path.join(Helper.working_directory, "scripts", "get-json.py"), key],
                                 cwd=Helper.working_directory, capture_output=True, text=True, timeout=15, env=env)
            data = json.loads(out.stdout or "{}")
        except Exception:
            return None
        content = data.get("Content") if isinstance(data, dict) else None
        if data.get("Type") != "ActionSet" or not isinstance(content, dict) or content.get("SetName") != actionSet:
            return None
        return content.get("Actions") or None

    @staticmethod
    async def execute_action(
        actionSet, actionName, *args, input_data="", app_id="", game_id=""
    ):
        try:
            result = ""
            json_result = {}
            action = Helper.get_action(actionSet, actionName)
            cmd = action["Command"]
            if cmd:
                decky_plugin.logger.info(f"execute_action app_id: {app_id}")
                decky_plugin.logger.info(f"execute_action game_id: {game_id}")
                result = await Helper.call_script(
                    os.path.expanduser(cmd),
                    *args,
                    input_data=input_data,
                    app_id=app_id,
                    game_id=game_id,
                )
                if Helper.verbose:
                    decky_plugin.logger.info(f"execute_action result: {_redact(f'{actionName} {result}')}")
                try:
                    json_result = json.loads(result)
                    if json_result["Type"] == "ActionSet":
                        decky_plugin.logger.info(
                            f"Init action set {json_result['Content']['SetName']}"
                        )
                        Helper.write_action_set_to_cache(
                            json_result["Content"]["SetName"],
                            json_result["Content"]["Actions"],
                        )
                except Exception as e:
                    decky_plugin.logger.info("Error parsing json result", e)
                    json_result = {
                        "Type": "Error",
                        "Content": {
                            "Message": f"Error parsing json result {e}",
                            "Data": result,
                            "ActionName": actionName,
                            "ActionSet": actionSet,
                        },
                    }
                return json_result
            return {
                "Type": "Error",
                "Content": {
                    "Message": f"Action not found {actionSet}, {actionName}",
                    "Data": result[:300],
                },
                "ActionName": actionName,
                "ActionSet": actionSet,
            }

        except Exception as e:
            decky_plugin.logger.error(f"Error executing action: {e}")
            return {
                "Type": "Error",
                "Content": {
                    "Message": "Action not found",
                    "Data": str(e),
                    "ActionName": actionName,
                    "ActionSet": actionSet,
                },
            }

    @staticmethod
    def write_action_set_to_cache(setName, actionSet, writeToDisk: bool = False):
        # Prevent cache from growing unbounded - limit to 100 entries
        if len(Helper.action_cache) > 100:
            # Remove oldest entries (FIFO)
            oldest_keys = list(Helper.action_cache.keys())[:50]
            for key in oldest_keys:
                del Helper.action_cache[key]

        Helper.action_cache[setName] = actionSet
        if writeToDisk:
            cache_dir = os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, ".cache")
            if not os.path.exists(cache_dir):
                os.makedirs(cache_dir)
            file_path = os.path.join(cache_dir, f"{setName}.json")

            # if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                json.dump(actionSet, f)

    @staticmethod
    async def ws_handler(request):
        if (request.headers.get("Origin") != Helper.WS_ORIGIN
                or not secrets.compare_digest(request.query.get("token", "").encode(),
                                              Helper.websocket_token.encode())):
            decky_plugin.logger.warning("ws_handler: connection refused")
            return web.Response(status=403)
        websocket = web.WebSocketResponse()
        await websocket.prepare(request)

        try:
            async for message in websocket:
                data = json.loads(message.data)
                decky_plugin.logger.info(f"ws_handler action: {str(data.get('action'))[:40]!r}")
                if data["action"] == "install_dependencies":
                    await Helper.pyexec_subprocess(
                        "./scripts/install_deps.sh",
                        websocket=websocket,
                        stream_output=True,
                    )
                if data["action"] == "uninstall_dependencies":
                    await Helper.pyexec_subprocess(
                        "./scripts/install_deps.sh uninstall",
                        websocket=websocket,
                        stream_output=True,
                    )

        except Exception as e:
            decky_plugin.logger.error(f"Error in ws_handler: {e}")
        finally:
            # Ensure websocket is properly closed
            if not websocket.closed:
                await websocket.close()

        return websocket

    async def start_ws_server():
        Helper.ws_loop = asyncio.get_event_loop()
        # Don't use ThreadPoolExecutor for async tasks - just call directly
        await Helper._start_ws_server_thread()

    @staticmethod
    async def _start_ws_server_thread():
        try:
            Helper.wsServerIsRunning = True
            port = 8765
            while Helper.wsServerIsRunning:
                try:
                    decky_plugin.logger.info(
                        f"Starting WebSocket server on port {port}"
                    )

                    # Helper.runner.setup()
                    Helper.app = web.Application()
                    Helper.app.router.add_get("/ws", Helper.ws_handler)
                    Helper.runner = web.AppRunner(Helper.app, access_log=None)
                    await Helper.runner.setup()
                    Helper.site = web.TCPSite(Helper.runner, "127.0.0.1", port)

                    Helper.websocket_port = port
                    await Helper.site.start()
                    break
                except OSError:
                    port += 1

            decky_plugin.logger.info("WebSocket server started")

        except Exception as e:
            decky_plugin.logger.error(f"Error in start_ws_server: {e}")

    async def stop_ws_server():
        try:
            decky_plugin.logger.info("Stopping WebSocket server")

            # Signal the server to stop
            Helper.wsServerIsRunning = False

            # Stop the site
            if Helper.site:
                decky_plugin.logger.info("Stopping site")
                await Helper.site.stop()
                decky_plugin.logger.info("Site stopped")

            # Cleanup the runner
            if Helper.runner:
                await Helper.runner.cleanup()
                decky_plugin.logger.info("Runner cleaned up")

            # Clear references
            Helper.site = None
            Helper.runner = None
            Helper.app = None

        except Exception as e:
            decky_plugin.logger.error(f"Error in stop_ws_server: {e}")
        finally:
            # Stop the event loop if it exists
            if Helper.ws_loop and Helper.ws_loop.is_running():
                Helper.ws_loop.stop()
            Helper.ws_loop = None
            Helper.wsServerIsRunning = False
            decky_plugin.logger.info("WebSocket server stopped")

    @staticmethod
    def get_installed_extensions():
        """
        Get list of installed extension directory names by checking for static.json files
        Searches in both plugin dir and runtime dir (data)
        Returns a list of unique extension names (directory names containing static.json)
        """
        extensions = set()

        # Search paths
        search_paths = [
            os.path.join(decky_plugin.DECKY_PLUGIN_DIR, "scripts", "Extensions"),
            os.path.join(
                decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "scripts", "Extensions"
            ),
        ]

        for base_path in search_paths:
            if not os.path.exists(base_path):
                continue

            try:
                # Walk through the Extensions directory
                for root, dirs, files in os.walk(base_path):
                    # If this directory contains static.json
                    if "static.json" in files:
                        # Get the directory name relative to Extensions
                        rel_path = os.path.relpath(root, base_path)
                        # If it's directly under Extensions (not the Extensions dir itself)
                        if rel_path != ".":
                            # Get just the top-level directory name
                            ext_name = rel_path.split(os.sep)[0]
                            extensions.add(ext_name)

            except Exception as e:
                decky_plugin.logger.error(
                    f"Error scanning extensions in {base_path}: {e}"
                )

        # Convert to sorted list
        result = sorted(list(extensions))
        decky_plugin.logger.info(f"Found installed extensions: {result}")
        return result


# import requests



# ── Connexion dans le navigateur de Steam (SkullKey #4) ─────────────────────
# Les fenêtres de connexion Epic / GOG / Amazon sont des applis GTK + WebKit2
# lancées comme un jeu. SteamOS d'origine n'a NI PyGObject NI WebKit2 (et son
# système est en lecture seule) → connexion impossible sur un Steam Deck.
# Repli : la page de connexion s'ouvre dans le navigateur intégré de Steam
# (Navigation.NavigateToExternalWeb côté interface) et on lit le code par le
# CDP de Steam (127.0.0.1:8080). Ce navigateur N'APPARAÎT PAS dans /json : seul
# Target.getTargets au niveau navigateur le liste (mesuré 04/10, Chrome 126).
BROWSER_LOGIN = {
    # Epic : legendary.gl renvoie vers la connexion Epic, qui finit sur une page
    # JSON contenant authorizationCode (l'URL ne contient pas le code).
    "Epic": {"match": "epicgames.com/id/api/redirect", "param": None},
    "GOG": {"match": "embed.gog.com/on_login_success", "param": "code"},
    "Amazon": {"match": "openid.oa2.authorization_code",
               "param": "openid.oa2.authorization_code"},
}


def _browser_login_platform(actionSet):
    """Magasin dont la connexion peut passer par le navigateur de Steam, ou None."""
    action = Helper.get_action(actionSet, "Login") or {}
    parts = (action.get("Command") or "").split()
    return next((x for x in parts if x in BROWSER_LOGIN or x in ("EA", "Xbox")), None)


class BrowserLogin:
    state = {"status": "idle"}          # idle | waiting | finishing | done | error
    task = None
    ea = None
    start_lock = asyncio.Lock()

    @staticmethod
    async def _cdp(ws, method, params=None, session=None, _ids=[0]):
        _ids[0] += 1
        my = _ids[0]
        msg = {"id": my, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        await ws.send_str(json.dumps(msg))
        while True:
            m = await asyncio.wait_for(ws.receive(), timeout=10)
            if m.type != aiohttp.WSMsgType.TEXT:
                raise RuntimeError(f"CDP fermé ({m.type})")
            d = json.loads(m.data)
            if d.get("id") == my:
                if "error" in d:
                    raise RuntimeError(d["error"].get("message"))
                return d.get("result") or {}

    @staticmethod
    async def _find_code(session, platform):
        """Une passe : cherche la page de redirection et en extrait le code."""
        from urllib.parse import urlparse, parse_qs
        rule = BROWSER_LOGIN[platform]
        async with session.get("http://127.0.0.1:8080/json/version") as r:
            ver = await r.json(content_type=None)
        async with session.ws_connect(ver["webSocketDebuggerUrl"], max_msg_size=0) as ws:
            targets = (await BrowserLogin._cdp(ws, "Target.getTargets")).get("targetInfos", [])
            for t in targets:
                url = t.get("url") or ""
                if t.get("type") != "page" or rule["match"] not in url:
                    continue
                if rule["param"]:
                    vals = parse_qs(urlparse(url).query).get(rule["param"])
                    if vals and vals[0]:
                        return vals[0]
                    continue
                # Epic : lire la page JSON.
                att = await BrowserLogin._cdp(ws, "Target.attachToTarget",
                                              {"targetId": t["targetId"], "flatten": True})
                sid = att.get("sessionId")
                try:
                    res = await BrowserLogin._cdp(ws, "Runtime.evaluate",
                                                  {"expression": "document.body ? document.body.innerText : ''",
                                                   "returnByValue": True}, session=sid)
                finally:
                    try:
                        await BrowserLogin._cdp(ws, "Target.detachFromTarget", {"sessionId": sid})
                    except Exception:
                        pass
                text = ((res.get("result") or {}).get("value") or "").strip()
                try:
                    code = json.loads(text).get("authorizationCode")
                except Exception:
                    code = None
                if code:
                    return code
        return None

    @staticmethod
    async def _watch(platform, deadline):
        async with aiohttp.ClientSession() as session:
            while time.time() < deadline and BrowserLogin.state.get("status") == "waiting":
                try:
                    code = await BrowserLogin._find_code(session, platform)
                except Exception as e:
                    decky_plugin.logger.warning(f"[browser-login] {e!r}")
                    code = None
                if code:
                    BrowserLogin.state = {"status": "finishing", "platform": platform}
                    out = await Helper.call_script(
                        "./scripts/skullkey.sh",
                        platform, "login-code", code)
                    ok = '"Error"' not in (out or "")
                    decky_plugin.logger.info(f"[browser-login] {platform} : code reçu, "
                                             f"connexion {'OK' if ok else 'en échec'}")
                    BrowserLogin.state = ({"status": "done", "platform": platform} if ok else
                                          {"status": "error", "platform": platform,
                                           "message": (out or "")[-300:]})
                    return
                await asyncio.sleep(1)
        if BrowserLogin.state.get("status") == "waiting":
            BrowserLogin.state = {"status": "error", "platform": platform, "message": "timeout"}



# ── Gestionnaire de Proton (demande user 07/10) ─────────────────────────────
# Proton communautaires installés dans compatibilitytools.d depuis la DERNIÈRE
# release GitHub de chaque projet, archive vérifiée en SHA-512 avant extraction
# (leçons du script GE de bc250-tweaks : lire le vrai nom d'archive dans l'API,
# ne jamais le deviner ; une archive tronquée casse Steam en silence). Le Proton
# de Valve, lui, s'installe par Steam (assistant d'installation, côté interface).
PROTON_SOURCES = {
    "ge": {"name": "GE-Proton", "repo": "GloriousEggroll/proton-ge-custom",
           "asset": r"-x86_64\.tar\.gz$"},
    "cachyos": {"name": "Proton-CachyOS", "repo": "CachyOS/proton-cachyos",
                "asset": r"-slr-x86_64\.tar\.xz$"},
}


def _extract_proton(archive, dest):
    """Unpack a Proton archive into `dest`, all or nothing.

    A link can point outside the folder, and a later member written THROUGH it
    lands there (#17): names, link targets and parents are all checked, nothing
    is ever written through a link, and the files only reach `dest` once the
    whole archive has been unpacked next to it.
    """
    import tarfile, tempfile
    max_files, max_bytes = 100_000, 12 * 2 ** 30      # a real one: 9 500 files, 1.6 GB

    def outside(path):
        path = os.path.normpath(path)
        return os.path.isabs(path) or path.split("/")[0] == ".."

    staging = tempfile.mkdtemp(prefix=".skullkey-proton-", dir=os.path.dirname(dest))
    try:
        with tarfile.open(archive) as tf:
            members, links, total = [], set(), 0
            for m in tf:
                name = os.path.normpath(m.name)
                total += m.size
                if len(members) >= max_files or total > max_bytes:
                    raise RuntimeError("archive too large")
                if not (m.isfile() or m.isdir() or m.issym() or m.islnk()):
                    raise RuntimeError(f"unexpected entry in archive: {m.name}")
                parts = name.split("/")
                if (outside(m.name) or ".." in m.name.split("/")
                        or any("/".join(parts[:i]) in links for i in range(1, len(parts)))
                        or (m.issym() and (os.path.isabs(m.linkname)
                                           or outside(os.path.join(os.path.dirname(name), m.linkname))))
                        or (m.islnk() and outside(m.linkname))):
                    raise RuntimeError(f"unsafe path in archive: {m.name}")
                if name in links:
                    raise RuntimeError(f"duplicate link in archive: {m.name}")
                if m.issym():
                    links.add(name)
                members.append(m)
            safe = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
            tf.extractall(staging, members, **safe)
        tops = os.listdir(staging)
        if not tops or not all(os.path.isfile(os.path.join(staging, t, "compatibilitytool.vdf")) for t in tops):
            raise RuntimeError("this archive is not a Proton build")
        for top in tops:
            target = os.path.join(dest, top)
            if os.path.islink(target):
                os.unlink(target)
            elif os.path.isdir(target):
                shutil.rmtree(target)
            shutil.move(os.path.join(staging, top), target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


class ProtonManager:
    state = {"status": "idle"}     # idle | downloading | verifying | extracting | done | error
    task = None

    @staticmethod
    def compat_dir():
        return os.path.join(decky_plugin.DECKY_USER_HOME, ".local", "share", "Steam",
                            "compatibilitytools.d")

    @staticmethod
    def _ssl():
        import ssl
        # Le Python de Decky n'a pas de magasin de certificats : on pointe celui
        # du système (chemins Fedora/Bazzite, Debian/SteamOS, Arch).
        for ca in ("/etc/pki/tls/certs/ca-bundle.crt", "/etc/ssl/certs/ca-certificates.crt",
                   "/etc/ssl/cert.pem"):
            if os.path.exists(ca):
                return ssl.create_default_context(cafile=ca)
        return ssl.create_default_context()

    @staticmethod
    def installed():
        d = ProtonManager.compat_dir()
        try:
            return sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n)))
        except OSError:
            return []

    @staticmethod
    async def latest(key):
        import re
        src = PROTON_SOURCES[key]
        url = f"https://api.github.com/repos/{src['repo']}/releases/latest"
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=ProtonManager._ssl())) as s:
            async with s.get(url, headers={"Accept": "application/vnd.github+json",
                                           "User-Agent": "SkullKey"}, timeout=aiohttp.ClientTimeout(total=20)) as r:
                rel = await r.json(content_type=None)
        assets = rel.get("assets") or []
        arc = next((a for a in assets if re.search(src["asset"], a.get("name", ""))), None)
        if not arc:
            return {"key": key, "name": src["name"], "error": "no x86_64 archive in latest release"}
        base = re.sub(r"\.tar\.(gz|xz)$", "", arc["name"])
        sha = next((a for a in assets if a.get("name") == base + ".sha512sum"), None)
        inst = ProtonManager.installed()
        tag = rel.get("tag_name") or base
        # Dossier extrait : GE = « GE-Proton11-7 » (ou suffixé -x86_64),
        # CachyOS = nom de l'archive sans extension.
        is_inst = any(n == tag or n.startswith(tag + "-") or n == base for n in inst)
        return {"key": key, "name": src["name"], "tag": tag, "url": arc["browser_download_url"],
                "size": arc.get("size", 0), "sha_url": sha["browser_download_url"] if sha else "",
                "installed": is_inst}

    @staticmethod
    async def install(key):
        import hashlib, tempfile
        st = ProtonManager.state
        tmp = None
        try:
            info = await ProtonManager.latest(key)
            if info.get("error"):
                raise RuntimeError(info["error"])
            if not info.get("sha_url"):
                raise RuntimeError("no SHA-512 checksum published for this release")
            ProtonManager.state = st = {"status": "downloading", "key": key, "tag": info["tag"],
                                        "done": 0, "total": info["size"]}
            ssl_ctx = ProtonManager._ssl()
            tmp = tempfile.NamedTemporaryFile(prefix="skullkey-proton-", delete=False,
                                              dir=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR)
            h = hashlib.sha512()
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=ssl_ctx)) as s:
                async with s.get(info["sha_url"], headers={"User-Agent": "SkullKey"}) as r:
                    expected = (await r.text()).split()[0].strip().lower()
                async with s.get(info["url"], headers={"User-Agent": "SkullKey"},
                                 timeout=aiohttp.ClientTimeout(total=None, sock_read=60)) as r:
                    r.raise_for_status()
                    async for chunk in r.content.iter_chunked(1 << 20):
                        tmp.write(chunk)
                        h.update(chunk)
                        st["done"] += len(chunk)
            tmp.close()
            st["status"] = "verifying"
            if h.hexdigest() != expected:
                raise RuntimeError("checksum mismatch — download corrupted, nothing was installed")
            st["status"] = "extracting"
            dest = ProtonManager.compat_dir()
            os.makedirs(dest, exist_ok=True)

            await asyncio.get_event_loop().run_in_executor(None, _extract_proton, tmp.name, dest)
            ProtonManager.state = {"status": "done", "key": key, "tag": info["tag"]}
            decky_plugin.logger.info(f"[proton] {info['tag']} installé dans {dest}")
        except Exception as e:
            decky_plugin.logger.error(f"[proton] install {key}: {e!r}")
            ProtonManager.state = {"status": "error", "key": key, "message": str(e)}
        finally:
            if tmp is not None:
                try:
                    tmp.close()
                    os.unlink(tmp.name)
                except Exception:
                    pass


def _decky_loader_identity():
    """(pid, start time) of the Decky Loader process this backend runs under, or
    None (not on Linux, or not started by Decky)."""
    import os
    pid = os.getppid()
    for _ in range(8):
        if pid <= 1:
            return None
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmdline = f.read()
            with open(f"/proc/{pid}/stat") as f:
                fields = f.read().rsplit(")", 1)[1].split()
        except (OSError, IndexError):
            return None
        if cmdline.startswith(b"Decky Loader"):
            return pid, fields[19]
        pid = int(fields[1])
    return None


async def _exit_with_decky_loader(log, interval=15):
    """A restart of plugin_loader leaves the old plugin backends running on
    their own (measured 02/11/2026: eight orphans, one growing to 4.5 GB).
    Leave as soon as the Decky Loader that started this backend is gone."""
    import asyncio
    import os
    identity = _decky_loader_identity()
    if identity is None:
        return
    pid, started = identity
    while True:
        await asyncio.sleep(interval)
        try:
            with open(f"/proc/{pid}/stat") as f:
                alive = f.read().rsplit(")", 1)[1].split()[19] == started
        except (OSError, IndexError):
            alive = False
        if not alive:
            log("Decky Loader is gone: stopping this orphaned plugin backend")
            os._exit(0)


class Plugin:
    async def _main(self):
        decky_plugin.logger.info("SkullKey starting up...")
        asyncio.create_task(_exit_with_decky_loader(decky_plugin.logger.warning))
        try:
            Helper.action_cache = {}
            if os.path.exists(
                os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "init.json")
            ):
                Helper.working_directory = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR
            else:
                Helper.working_directory = decky_plugin.DECKY_PLUGIN_DIR

            decky_plugin.logger.info(
                f"plugin: {decky_plugin.DECKY_PLUGIN_NAME} dir: {decky_plugin.DECKY_PLUGIN_RUNTIME_DIR}"
            )
            # pass cmd argument to _call_script method
            decky_plugin.logger.info("SkullKey initializing")
            result = await Helper.execute_action("init", "init")
            decky_plugin.logger.info("SkullKey initialized")
            try:
                repaired = self._prefixes_mod().repair_existing()
                if repaired:
                    decky_plugin.logger.info(f"[prefixes] checked {repaired} existing custom prefixes")
            except Exception as e:
                decky_plugin.logger.warning(f"[prefixes] repair: {e!r}")
            if Helper.verbose:
                decky_plugin.logger.info(f"init result: {result}")
            await Helper.start_ws_server()
            decky_plugin.logger.info("SkullKey started")
            # Schedule the silent auto-update as a module-level coroutine —
            # decky's method dispatch doesn't bind `self` for a task created
            # from inside _main, so keep it self-free.
            _spawn(_auto_update_check())
            _spawn(_ensure_deps())
            _spawn(_resume_downloads())
            _spawn(_games_autoupdate())
            _spawn(_remount_watch())

        except Exception as e:
            decky_plugin.logger.error(f"Error in _main: {e}")

    async def check_update(self):
        return await updater.check()

    async def get_version(self):
        return updater.get_current_version()

    async def apply_update(self, url=""):
        # `url` is what older interfaces send: the updater finds its own (#17).
        res = await updater.apply()
        # Writing the files is not loading them. The frontend takes it from
        # here: it asks the loader to re-import THIS plugin. Restarting
        # plugin_loader from the backend would stop every other plugin.
        return res

    async def take_pending_update(self):
        """Hand the failed-update notice to the frontend, once.

        Cleared on read: the notification must fire ONCE, not on every QAM open.
        """
        global _PENDING_UPDATE
        pending, _PENDING_UPDATE = _PENDING_UPDATE, None
        return pending or {}

    async def get_autoupdate(self):
        return updater.is_autoupdate_enabled()

    async def take_port_update_events(self):
        """Relay completed automatic game updates once, even with QAM closed."""
        directory = os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "ports_update_events")
        events = []
        if not os.path.isdir(directory):
            return events
        for name in sorted(os.listdir(directory))[:20]:
            if not name.endswith(".json"):
                continue
            path = os.path.join(directory, name)
            try:
                with open(path) as handle:
                    event = json.load(handle)
                if isinstance(event, dict) and event.get("name"):
                    events.append(event)
                os.unlink(path)
            except Exception as error:
                decky_plugin.logger.warning(f"[portsupd] event read failed: {error}")
        return events

    # ── Emplacement des préfixes (SkullKey #5) ─────────────────────────────
    # La logique vit dans scripts/shared/prefixes.py (partagée avec les scripts
    # des magasins) ; ici, seulement lire / écrire le dossier choisi.
    @staticmethod
    def _prefixes_mod():
        os.environ["DECKY_PLUGIN_RUNTIME_DIR"] = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR
        os.environ["DECKY_USER_HOME"] = decky_plugin.DECKY_USER_HOME
        d = os.path.join(decky_plugin.DECKY_PLUGIN_DIR, "scripts", "shared")
        if d not in sys.path:
            sys.path.insert(0, d)
        import prefixes
        return prefixes

    # Steam main-menu entry (same option as Steamcord #86). Steam's localStorage
    # can come back with an older value after a restart, so this file decides.
    @staticmethod
    def _menu_path():
        return os.path.join(decky_plugin.DECKY_PLUGIN_SETTINGS_DIR, "menu-entry.json")

    async def get_menu_entry(self):
        try:
            with open(self._menu_path(), encoding="utf-8") as f:
                value = json.load(f).get("menu")
        except Exception:
            return None
        return value if value in ("on", "off") else None

    async def set_menu_entry(self, on=True):
        p = self._menu_path()
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"menu": "on" if on else "off"}, f)
            os.replace(p + ".tmp", p)
        except Exception as e:
            decky_plugin.logger.warning(f"[menu] save: {e!r}")
            return {"ok": False}
        return {"ok": True}

    async def get_prefix_root(self):
        try:
            return self._prefixes_mod().load().get("root") or ""
        except Exception as e:
            decky_plugin.logger.warning(f"[prefixes] get: {e!r}")
            return ""

    async def set_prefix_root(self, path=""):
        try:
            return {"ok": True, "root": self._prefixes_mod().set_root(path or "")}
        except Exception as e:
            decky_plugin.logger.warning(f"[prefixes] set: {e!r}")
            return {"ok": False, "error": str(e)}

    async def list_drives(self):
        try:
            self._prefixes_mod()  # puts scripts/shared on sys.path
            import drives
            return drives.list_drives(decky_plugin.DECKY_USER_HOME)
        except Exception as e:
            decky_plugin.logger.warning(f"[drives] list: {e!r}")
            return []

    async def set_install_root(self, path=""):
        try:
            self._prefixes_mod()
            import drives
            allowed = [d["path"] for d in drives.list_drives(decky_plugin.DECKY_USER_HOME) if not d["system"]]
            Helper.pending_install_root = path if path in allowed else ""
            return {"ok": True, "root": Helper.pending_install_root}
        except Exception as e:
            decky_plugin.logger.warning(f"[drives] set: {e!r}")
            Helper.pending_install_root = ""
            return {"ok": False, "error": str(e)}

    async def compat_check(self, name=""):
        """Known anti-cheat problem on Linux for this title (any store)."""
        try:
            import compat
            return await asyncio.get_event_loop().run_in_executor(None, compat.check, name)
        except Exception as e:
            decky_plugin.logger.warning(f"[compat] {e!r}")
            return None

    async def move_game(self, actionSet, shortname, drive=""):
        """Move an installed game to another drive (GOG, Amazon, Epic,
        Classics, Discs). Returns {"ok", "path"} or {"ok": False, "error"}."""
        try:
            import drives
            import move_game as mg
            allowed = [d["path"] for d in drives.list_drives(decky_plugin.DECKY_USER_HOME) if not d["system"]]
            if drive and drive not in allowed:
                return {"ok": False, "error": "This drive is not available."}
            default = os.path.join(decky_plugin.DECKY_USER_HOME, "Games",
                                   {"PortsActions": "ports", "DisksActions": "Disques"}.get(actionSet)
                                   or mg.DB_STORES.get(actionSet, ("", "games"))[1])
            path = await asyncio.get_event_loop().run_in_executor(None, mg.move, actionSet, shortname, drive, default)
            return {"ok": True, "path": path}
        except Exception as e:
            decky_plugin.logger.warning(f"[move] {actionSet} {shortname}: {e!r}")
            return {"ok": False, "error": str(e)}

    @staticmethod
    def _free_games_region():
        """(country, locale) for the Epic API, from the system language."""
        lang = (os.environ.get("LANG") or "en_US").split(".")[0]
        country = lang.split("_")[1] if "_" in lang else "US"
        return country, lang.replace("_", "-")

    async def free_games_events(self):
        """New free games to announce (Epic, GOG, Steam, Prime Gaming…)."""
        try:
            import free_games
            country, locale = Plugin._free_games_region()
            return await asyncio.get_event_loop().run_in_executor(None, free_games.new_events, country, locale)
        except Exception as e:
            decky_plugin.logger.warning(f"[free-games] events: {e!r}")
            return []

    async def free_games_list(self, force=False):
        """Current offers, the stores and which are switched on."""
        try:
            import free_games
            country, locale = Plugin._free_games_region()
            st = await asyncio.get_event_loop().run_in_executor(
                None, lambda: free_games.refresh(bool(force), country, locale))
            return {"offers": st["offers"], "enabled": st["enabled"],
                    "stores": [{"key": k, "label": v[0]} for k, v in free_games.STORES.items()]}
        except Exception as e:
            decky_plugin.logger.warning(f"[free-games] list: {e!r}")
            return {"offers": [], "enabled": [], "stores": []}

    async def free_games_set(self, store, enabled):
        try:
            import free_games
            return free_games.set_enabled(store, bool(enabled))
        except Exception as e:
            decky_plugin.logger.warning(f"[free-games] set: {e!r}")
            return []

    async def game_size(self, actionSet, shortname):
        """Bytes the installed game takes on disk (0 when its folder is unknown)."""
        def blocking():
            env = dict(os.environ, DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            # settings.sh sets the current Steam account folder (EA needs it).
            env["DECKY_PLUGIN_DIR"] = Helper.working_directory
            r = subprocess.run(["bash", "-c", 'source "$1/scripts/settings.sh" >/dev/null 2>&1; '
                                'exec /usr/bin/python3 "$1/scripts/game_path.py" "$2" "$3"',
                                "_", Helper.working_directory, actionSet, shortname],
                               capture_output=True, text=True, timeout=30, env=env)
            folders = [l for l in r.stdout.splitlines() if l.strip()]
            if not folders:
                return 0
            r = subprocess.run(["du", "-scb", "--", *folders], capture_output=True, text=True, timeout=180, env=env)
            try:
                return int(r.stdout.strip().splitlines()[-1].split()[0])
            except (IndexError, ValueError):
                return 0
        try:
            return await asyncio.get_event_loop().run_in_executor(None, blocking)
        except Exception as e:
            decky_plugin.logger.warning(f"[size] {actionSet} {shortname}: {e!r}")
            return 0

    @staticmethod
    def _queue_file():
        return os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "download_queue.json")

    async def queue_get(self):
        """The cross-store download queue: {"current": item|None, "pending": [items]}."""
        try:
            with open(Plugin._queue_file()) as f:
                data = json.load(f)
            return {"current": data.get("current"), "pending": list(data.get("pending") or [])}
        except (OSError, ValueError):
            return {"current": None, "pending": []}

    async def queue_set(self, state):
        tmp = Plugin._queue_file() + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"current": state.get("current"), "pending": state.get("pending") or []}, f)
        os.replace(tmp, Plugin._queue_file())
        return True

    async def download_control(self, store, gid, action):
        """Pause or resume one download (see scripts/downloads.py)."""
        def blocking():
            env = dict(os.environ, DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR,
                       DECKY_PLUGIN_LOG_DIR=decky_plugin.DECKY_PLUGIN_LOG_DIR, DECKY_PLUGIN_DIR=Helper.working_directory)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            r = subprocess.run(["bash", "-c", 'source "$1/scripts/settings.sh" >/dev/null 2>&1; '
                                'exec /usr/bin/python3 "$1/scripts/downloads.py" control "$2" "$3" "$4"',
                                "_", Helper.working_directory, store, gid, action],
                               capture_output=True, text=True, timeout=30, env=env)
            return json.loads(r.stdout or "false")
        try:
            return await asyncio.get_event_loop().run_in_executor(None, blocking)
        except Exception as e:
            decky_plugin.logger.warning(f"[downloads] control: {e!r}")
            return False

    @staticmethod
    def _logo_tool(args, stdin=None):
        env = dict(os.environ, DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR)
        orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
        if orig is not None:
            env["LD_LIBRARY_PATH"] = orig
        else:
            env.pop("LD_LIBRARY_PATH", None)
        r = subprocess.run(["/usr/bin/python3", os.path.join(Helper.working_directory, "scripts", "steam_logo.py"), *args],
                           input=stdin, capture_output=True, text=True, timeout=40, env=env)
        return r.stdout.strip()

    async def sgdb_has_key(self):
        return await asyncio.get_event_loop().run_in_executor(None, lambda: Plugin._logo_tool(["--has-key"]) == "yes")

    async def sgdb_set_key(self, key):
        """Checks the player's SteamGridDB key, then keeps it on this machine
        only (passed on stdin, never on a command line)."""
        return await asyncio.get_event_loop().run_in_executor(
            None, lambda: Plugin._logo_tool(["--set-key"], stdin=str(key)) == "ok")

    async def steam_logo(self, title):
        """Transparent logo from the game's Steam page (data: URI) or ""."""
        def blocking():
            env = dict(os.environ, DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            r = subprocess.run(["/usr/bin/python3", os.path.join(Helper.working_directory, "scripts", "steam_logo.py"), title],
                               capture_output=True, text=True, timeout=40, env=env)
            return r.stdout.strip()
        try:
            return await asyncio.get_event_loop().run_in_executor(None, blocking)
        except Exception as e:
            decky_plugin.logger.warning(f"[steam-logo] {e!r}")
            return ""

    async def downloads_list(self):
        """Downloads in progress across every store (see scripts/downloads.py)."""
        def blocking():
            env = dict(os.environ, DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR,
                       DECKY_PLUGIN_LOG_DIR=decky_plugin.DECKY_PLUGIN_LOG_DIR, DECKY_PLUGIN_DIR=Helper.working_directory)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            r = subprocess.run(["bash", "-c", 'source "$1/scripts/settings.sh" >/dev/null 2>&1; '
                                'exec /usr/bin/python3 "$1/scripts/downloads.py"', "_", Helper.working_directory],
                               capture_output=True, text=True, timeout=30, env=env)
            return json.loads(r.stdout or "[]")
        try:
            return await asyncio.get_event_loop().run_in_executor(None, blocking)
        except Exception as e:
            decky_plugin.logger.warning(f"[downloads] {e!r}")
            return []

    async def platforms_get(self):
        """Every store/media tab with whether it is switched on."""
        try:
            env = dict(os.environ, SK_ALL_TABS="1", DECKY_PLUGIN_RUNTIME_DIR=decky_plugin.DECKY_PLUGIN_RUNTIME_DIR)
            orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if orig is not None:
                env["LD_LIBRARY_PATH"] = orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
            out = subprocess.run(["/usr/bin/python3", os.path.join(Helper.working_directory, "scripts", "get-json.py"),
                                  "skullkey-tabs"], cwd=Helper.working_directory, capture_output=True, text=True,
                                 timeout=15, env=env)
            tabs = json.loads(out.stdout)["Content"]["Tabs"]
            disabled = set(Plugin._platforms_disabled())
            return [{"ActionId": t["ActionId"], "Title": t["Title"], "Category": t.get("Category", "games"),
                     "enabled": t["ActionId"] not in disabled} for t in tabs]
        except Exception as e:
            decky_plugin.logger.warning(f"[platforms] list: {e!r}")
            return []

    @staticmethod
    def _platforms_disabled():
        try:
            with open(os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "platforms.json")) as f:
                return list(json.load(f).get("disabled") or [])
        except (OSError, ValueError):
            return []

    async def platforms_set(self, actionId, enabled):
        disabled = set(Plugin._platforms_disabled())
        if enabled:
            disabled.discard(actionId)
        else:
            disabled.add(actionId)
        path = os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "platforms.json")
        with open(path + ".tmp", "w") as f:
            json.dump({"disabled": sorted(disabled)}, f)
        os.replace(path + ".tmp", path)
        return {"ok": True}

    async def set_autoupdate(self, enabled):
        return updater.set_autoupdate_enabled(enabled)

    async def reload(self):
        try:
            Helper.action_cache = {}
            if os.path.exists(
                os.path.join(decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "init.json")
            ):
                Helper.working_directory = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR
            else:
                Helper.working_directory = decky_plugin.DECKY_PLUGIN_DIR

            decky_plugin.logger.info(
                f"plugin: {decky_plugin.DECKY_PLUGIN_NAME} dir: {decky_plugin.DECKY_PLUGIN_RUNTIME_DIR}"
            )
            # pass cmd argument to _call_script method
            result = await Helper.execute_action("init", "init")
            try:
                self._prefixes_mod().repair_existing()
            except Exception as e:
                decky_plugin.logger.warning(f"[prefixes] repair: {e!r}")
            if Helper.verbose:
                decky_plugin.logger.info(f"init result: {result}")
        except Exception as e:
            decky_plugin.logger.error(f"Error in _main: {e}")

    async def has_action(self, actionSet, actionName):
        """L'action existe-t-elle pour ce magasin ? Appeler une action absente
        ouvre une fenêtre d'erreur côté interface : les boutons optionnels
        (réglages, supprimer le client) demandent d'abord ici (SkullKey #4)."""
        try:
            return Helper.get_action(actionSet, actionName) is not None
        except Exception:
            return False

    async def browser_login_needed(self, actionSet=None):
        """True si la fenêtre de connexion GTK/WebKit ne peut pas s'ouvrir
        (SteamOS d'origine) → l'interface passe par le navigateur de Steam.
        ~/.config/skullkey-force-browser-login force ce chemin (tests, ou si la
        fenêtre GTK pose problème).
        Battle.net et Ubisoft se connectent dans leur propre client (Proton),
        sans navigateur : pour eux, toujours False (SkullKey #15)."""
        if actionSet and not _browser_login_platform(actionSet):
            return False
        if os.path.exists(os.path.join(decky_plugin.DECKY_USER_HOME, ".config",
                                       "skullkey-force-browser-login")):
            return True
        try:
            p = await asyncio.create_subprocess_exec(
                "/usr/bin/env", "python3", "-c",
                'import gi; gi.require_version("Gtk","3.0"); gi.require_version("WebKit2","4.1")',
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            return (await p.wait()) != 0
        except Exception:
            return True

    async def browser_login_start(self, actionSet):
        """Démarre la connexion dans le navigateur de Steam pour le magasin de
        `actionSet` ; renvoie l'URL que l'interface ouvre."""
        async with BrowserLogin.start_lock:
            # Decky's legacy API passes the Plugin class itself as self.
            # An explicit call also works when invoked on a regular instance.
            return await Plugin._browser_login_start(self, actionSet)

    async def _browser_login_start(self, actionSet):
        try:
            platform = _browser_login_platform(actionSet)
            if not platform:
                return {"ok": False, "error": f"unsupported store ({actionSet})"}
            if BrowserLogin.ea is not None:
                await BrowserLogin.ea.close()
                BrowserLogin.ea = None
            if BrowserLogin.task and not BrowserLogin.task.done():
                BrowserLogin.task.cancel()
            if platform == "Xbox":
                # Microsoft sign-in runs in a Steam browser page this worker
                # drives itself; the KDE Wallet prompt must be visible first.
                try:
                    _xbox_keyring.install(decky_plugin.DECKY_USER_HOME)
                except Exception:
                    pass
                worker = _xbox_login.XboxSteamBrowser(
                    logger=lambda msg: decky_plugin.logger.info(msg))
                BrowserLogin.ea = worker
                BrowserLogin.state = {"status": "idle"}
                result = await worker.start()
                decky_plugin.logger.info("[browser-login] Xbox : " + ("ready" if result.get("ok") else "failed"))
                return result
            if platform == "EA":
                # Maxima needs its own live OAuth process and loopback callback,
                # not the login-url/login-code protocol of Epic/GOG/Amazon.
                worker = _ea_browser.EASteamBrowser()
                BrowserLogin.ea = worker
                BrowserLogin.state = {"status": "idle"}
                environment = Helper.get_environment("EA")
                environment["PATH"] = "/usr/local/bin:/usr/bin:/bin"
                result = await worker.start(
                    ["/usr/bin/bash", "./scripts/skullkey.sh", "EA", "login-browser"],
                    Helper.working_directory, environment)
                # No result/URL/exception text in logger: OAuth stays private.
                decky_plugin.logger.info("[browser-login] EA : " + ("ready" if result.get("ok") else "failed"))
                return result
            out = await Helper.call_script(
                "./scripts/skullkey.sh",
                platform, "login-url")
            url = (json.loads(out or "{}").get("Content") or {}).get("Url")
            if not url:
                return {"ok": False, "error": (out or "no url")[-300:]}
            if BrowserLogin.task and not BrowserLogin.task.done():
                BrowserLogin.task.cancel()
            BrowserLogin.state = {"status": "waiting", "platform": platform}
            BrowserLogin.task = asyncio.get_event_loop().create_task(
                BrowserLogin._watch(platform, time.time() + 600))
            decky_plugin.logger.info(f"[browser-login] {platform} : page ouverte")
            return {"ok": True, "url": url, "platform": platform}
        except Exception as e:
            decky_plugin.logger.error(f"[browser-login] start: {e!r}")
            return {"ok": False, "error": str(e)}

    async def browser_login_status(self):
        if BrowserLogin.ea is not None:
            return BrowserLogin.ea.state
        return BrowserLogin.state

    async def browser_login_cancel(self):
        if BrowserLogin.ea is not None:
            BrowserLogin.ea.state = {"status": "idle", "platform": "EA"}
            await BrowserLogin.ea.close()
            BrowserLogin.ea = None
        if BrowserLogin.state.get("status") == "waiting":
            BrowserLogin.state = {"status": "idle"}
        return {"ok": True}

    async def proton_list(self):
        out = []
        for key in PROTON_SOURCES:
            try:
                out.append(await ProtonManager.latest(key))
            except Exception as e:
                out.append({"key": key, "name": PROTON_SOURCES[key]["name"], "error": str(e)})
        return {"sources": out, "installed": ProtonManager.installed()}

    async def proton_install(self, key):
        if key not in PROTON_SOURCES:
            return {"ok": False, "error": "unknown source"}
        if ProtonManager.task and not ProtonManager.task.done():
            return {"ok": False, "error": "busy"}
        ProtonManager.state = {"status": "downloading", "key": key, "done": 0, "total": 0}
        ProtonManager.task = asyncio.get_event_loop().create_task(ProtonManager.install(key))
        return {"ok": True}

    async def proton_status(self):
        return ProtonManager.state

    async def get_websocket_address(self):
        return f"ws://127.0.0.1:{Helper.websocket_port}/ws?token={Helper.websocket_token}"

    # ...

    async def execute_action(
        self, actionSet, actionName, inputData="", gameId="", appId="", *args, **kwargs
    ):
        try:
            decky_plugin.logger.info(f"execute_action: {actionSet} {actionName} ")

            if isinstance(inputData, (dict, list)):
                inputData = json.dumps(inputData)

            # The drive chosen in the install dialog applies to this one
            # Download only, never to later actions.
            if actionName == "Download":
                Helper.active_install_root = Helper.pending_install_root
            Helper.pending_install_root = ""
            try:
                if actionName == "Download":
                    blocked = await self._space_check(self, actionSet, kwargs, args)
                    if blocked:
                        return blocked
                result = await Helper.execute_action(
                    actionSet,
                    actionName,
                    *args,
                    *kwargs.values(),
                    input_data=inputData,
                    game_id=gameId,
                    app_id=appId,
                )
            finally:
                Helper.active_install_root = ""
            if Helper.verbose:
                decky_plugin.logger.info(f"execute_action result: {_redact(f'{actionName} {result}')}")
            return self._clarify(self, actionSet, actionName, result, kwargs)
        except Exception as e:
            decky_plugin.logger.error(f"Error in execute_action: {e}")
            return self._clarify(self, actionSet, actionName, {"Type": "Error", "Content": {
                "Message": f"SkullKey could not run this action: {e}", "Data": ""}}, kwargs)

    # ── clear errors for every store and tool (see scripts/clear_errors.py) ──

    @staticmethod
    def _shortname(kwargs, args):
        name = (kwargs or {}).get("shortname")
        if not name and args:
            name = args[0]
        return str(name or "")

    async def _space_check(self, actionSet, kwargs, args):
        """Refuse a download the chosen drive cannot hold, before it starts."""
        import clear_errors
        shortname = self._shortname(kwargs, args)
        content = {}
        try:
            size = await asyncio.wait_for(Helper.execute_action(actionSet, "GetGameSize", shortname, "false"), 45)
            if isinstance(size, dict) and isinstance(size.get("Content"), dict):
                content = size["Content"]
        except Exception as e:
            decky_plugin.logger.info(f"[space] size of {actionSet}/{shortname} unknown: {e!r}")
        need = clear_errors.needed_bytes(content)
        extra = 0
        if actionSet == "EAActions":
            # Maxima's first install also sets up Proton and the Steam runtime.
            import glob
            runtime = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR
            if not glob.glob(os.path.join(runtime, "accounts", "*", "ea", "data", "maxima", "wine", "proton")):
                extra = 3 << 30
        target = Helper.active_install_root or decky_plugin.DECKY_USER_HOME
        problem = clear_errors.space_problem(target, need, extra)
        decky_plugin.logger.info(f"[space] {actionSet}/{shortname} need={need} extra={extra} "
                                 f"target={target} → {'blocked' if problem else 'ok'}")
        if not problem:
            return None
        message = clear_errors.english("no_space", problem["Need"], problem["Free"], problem["Drive"])
        content = {"Message": message, "Data": "", "ActionSet": actionSet, "ActionName": "Download", **problem}
        content["LogPath"] = clear_errors.write_log(
            decky_plugin.DECKY_PLUGIN_LOG_DIR, actionSet, "Download", "no_space", message,
            context={"Game": shortname, "Needed": clear_errors.human(problem["Need"]),
                     "Free": clear_errors.human(problem["Free"]), "Drive": problem["Drive"]})
        return {"Type": "Error", "Content": content}

    def _clarify(self, actionSet, actionName, result, kwargs):
        """Give every error a cause code the panel can word, and a log file."""
        import clear_errors
        if not isinstance(result, dict):
            return result
        content = result.get("Content")
        try:
            if result.get("Type") == "Error":
                if not isinstance(content, dict):
                    content = {"Message": str(content or ""), "Data": ""}
                    result["Content"] = content
                text = f"{content.get('Message', '')}\n{content.get('Data', '')}"
                code = content.get("Code") or clear_errors.classify(text)
                content["Code"] = code
                content.setdefault("ActionSet", actionSet)
                content.setdefault("ActionName", actionName)
                if not content.get("LogPath"):
                    content["LogPath"] = clear_errors.write_log(
                        decky_plugin.DECKY_PLUGIN_LOG_DIR, actionSet, actionName, code,
                        content.get("Message", ""), content.get("Data", ""),
                        context={"Game": self._shortname(kwargs, ())})
            elif isinstance(content, dict) and isinstance(content.get("Error"), str) and content["Error"].strip():
                # A failure reported while a game installs (every store's progress).
                code = content.get("ErrorCode") or clear_errors.classify(content["Error"])
                content["ErrorCode"] = code
                content["LogPath"] = clear_errors.write_log(
                    decky_plugin.DECKY_PLUGIN_LOG_DIR, actionSet, actionName, code,
                    clear_errors.english(code), content["Error"],
                    context={"Game": self._shortname(kwargs, ()),
                             "Progress": f"{content.get('Percentage', '?')} %"})
        except Exception as e:
            decky_plugin.logger.warning(f"[errors] could not clarify {actionSet}/{actionName}: {e!r}")
        return result

    async def download_custom_backend(self, url, backup: bool = False):
        try:
            runtime_dir = decky_plugin.DECKY_PLUGIN_RUNTIME_DIR
            decky_plugin.logger.info(f"Downloading file from {url}")

            # Create a temporary file to save the downloaded zip file
            temp_file = "/tmp/custom_backend.zip"
            # disabling ssl verfication for testing, github doesn't seem to have a valid ssl cert, seems wrong
            async with aiohttp.ClientSession(
                connector=aiohttp.TCPConnector(ssl=False)
            ) as session:
                decky_plugin.logger.info(f"Downloading {url}")
                async with session.get(url, allow_redirects=True) as response:
                    decky_plugin.logger.debug(f"Response status: {response}")
                    # assert response.status == 200
                    with open(temp_file, "wb") as f:
                        while True:
                            chunk = await response.content.readany()
                            if not chunk:
                                break
                            f.write(chunk)
            decky_plugin.logger.debug(f"Downloaded {temp_file} from {url}")
            # Extract the contents of the zip file to the runtime directory

            if backup:
                # Find the latest backup folder
                decky_plugin.logger.info("Creating backup")
                backup_dir = os.path.join(runtime_dir, "backup")
                backup_count = 1
                while os.path.exists(f"{backup_dir} {backup_count}"):
                    backup_count += 1
                latest_backup_dir = f"{backup_dir} {backup_count}"
                decky_plugin.logger.info(f"Creating backup at {latest_backup_dir}")

                # Create the latest backup folder
                os.makedirs(latest_backup_dir, exist_ok=True)

                # Move non-backup files to the latest backup folder
                for item in os.listdir(runtime_dir):
                    item_path = os.path.join(runtime_dir, item)
                    if (
                        os.path.isfile(item_path) or os.path.isdir(item_path)
                    ) and not item.startswith("backup"):
                        if item.endswith(".db"):
                            shutil.copy(item_path, latest_backup_dir)
                        else:
                            shutil.move(item_path, latest_backup_dir)
                decky_plugin.logger.info("Backup completed successfully")

            with zipfile.ZipFile(temp_file, "r") as zip_ref:
                zip_ref.extractall(runtime_dir)
                scripts_dir = os.path.join(
                    decky_plugin.DECKY_PLUGIN_RUNTIME_DIR, "scripts"
                )
                for root, dirs, files in os.walk(scripts_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        os.chmod(file_path, 0o755)

            decky_plugin.logger.info("Download and extraction completed successfully")

        except Exception as e:
            decky_plugin.logger.error(f"Error in download_custom_backend: {e}")
        finally:
            # Clean up temp file
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    decky_plugin.logger.info(f"Cleaned up temp file: {temp_file}")
                except Exception as e:
                    decky_plugin.logger.warning(f"Failed to remove temp file: {e}")

    async def get_logs(self):
        log_dir = decky_plugin.DECKY_PLUGIN_LOG_DIR
        log_files = []
        for file in os.listdir(log_dir):
            if file.endswith(".log"):
                file_path = os.path.join(log_dir, file)
                with open(file_path, "r") as f:
                    content = f.read()
                    log_files.append({"FileName": file, "Content": content})
        log_files.sort(key=lambda x: x["FileName"], reverse=True)
        with open(
            os.path.join(
                decky_plugin.DECKY_USER_HOME, ".local/share/Steam/logs/console_log.txt"
            ),
            "r",
        ) as f:
            content = f.read()
            log_files.append({"FileName": "console_log.txt", "Content": content})

        return log_files

    async def _unload(self):
        try:
            decky_plugin.logger.info("Starting plugin unload...")
            if BrowserLogin.ea is not None:
                BrowserLogin.ea.abort()

            # Cancel our own background tasks — and only those.
            # This used to sweep asyncio.all_tasks(), which has two problems:
            # the unload coroutine is itself a running task, so it cancelled
            # itself and recursed through Task.cancel() until Python gave up
            # with a RecursionError (leaving everything below this line
            # unexecuted), and the rest of the sweep hit tasks belonging to
            # Decky's own machinery rather than to this plugin.
            tasks = [t for t in _bg_tasks if not t.done()]
            if tasks:
                decky_plugin.logger.info(f"Cancelling {len(tasks)} pending tasks...")
                for task in tasks:
                    task.cancel()

            # Nothing below may depend on an await resuming. Decky stops running
            # this loop as soon as _unload suspends, so anything after a real
            # suspension point simply never happens — which is why the old code
            # never reached this point even before the RecursionError: its
            # gather() on the cancelled tasks was never resumed. Cancellation
            # itself is synchronous, so the tasks are told to stop either way.
            Helper.action_cache.clear()
            Helper.wsServerIsRunning = False

            decky_plugin.logger.info("SkullKey out!")

            # LAST, and knowingly so: stopping the aiohttp site waits for its
            # handlers, i.e. a real suspension — which, per the note above, never
            # resumes here. Measured on Steamcord 2026-09-22: the loader then
            # SIGKILLs the plugin exactly 5 s later, every single reload. Sitting
            # at the end, it costs nothing (the process is about to die, so the
            # port goes with it) instead of taking the whole unload down with it.
            await Helper.stop_ws_server()
        except Exception as e:
            decky_plugin.logger.error(f"Error during unload: {e}")

    async def _migration(self):
        plugin_dir = "SkullKey"
        decky_plugin.logger.info("Migrating")
        # Here's a migration example for logs:
        # - `~/.config/decky-template/template.log` will be migrated to `decky_plugin.DECKY_PLUGIN_LOG_DIR/template.log`
        decky_plugin.migrate_logs(
            os.path.join(
                decky_plugin.DECKY_USER_HOME, ".config", plugin_dir, "template.log"
            )
        )
        # Here's a migration example for settings:
        # - `~/homebrew/settings/template.json` is migrated to `decky_plugin.DECKY_PLUGIN_SETTINGS_DIR/template.json`
        # - `~/.config/decky-template/` all files and directories under this root are migrated to `decky_plugin.DECKY_PLUGIN_SETTINGS_DIR/`
        decky_plugin.migrate_settings(
            os.path.join(decky_plugin.DECKY_HOME, "settings", "template.json"),
            os.path.join(decky_plugin.DECKY_USER_HOME, ".config", plugin_dir),
        )
        # Here's a migration example for runtime data:
        # - `~/homebrew/template/` all files and directories under this root are migrated to `decky_plugin.DECKY_PLUGIN_RUNTIME_DIR/`
        # - `~/.local/share/decky-template/` all files and directories under this root are migrated to `decky_plugin.DECKY_PLUGIN_RUNTIME_DIR/`
        decky_plugin.migrate_runtime(
            os.path.join(decky_plugin.DECKY_HOME, plugin_dir),
            os.path.join(decky_plugin.DECKY_USER_HOME, ".local", "share", plugin_dir),
        )
