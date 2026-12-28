#!/usr/bin/env bash
# Amazon extension dependencies: nile (the Amazon Games client used by Heroic),
# installed in a dedicated venv built with the Homebrew python.
# nile's pyproject lacks a packages config (fails with modern setuptools), so
# we clone, patch and install from the local copy.
VENV="${HOME}/.local/share/skullkey-nile"
NILE_REPO="https://github.com/imLinguin/nile"
# nile v1.2.0. Never "the latest" (#17): since 2026-10-29 it misses one of its
# own files and does not start.
NILE_COMMIT="1ed408ab51709e294034be7b1662288da840ff7f"
REQUIREMENTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/requirements.txt"

# Auto-détection du python pour builder le venv, SELON L'OS (cf GOG) :
# Homebrew sur Bazzite/SteamOS (python système sans headers), sinon python
# système sur Arch/CachyOS/Fedora/Debian (headers dispo).
PY=""
pick_python() {
    local brew_py="/home/linuxbrew/.linuxbrew/bin/python3"
    if [ -x "${brew_py}" ]; then PY="${brew_py}"; return 0; fi
    # Debian/Ubuntu : `import venv` passe mais la CRÉATION échoue (ensurepip
    # strippé du paquet de base, il faut python3-venv) → tester ensurepip.
    if command -v python3 >/dev/null 2>&1 && python3 -c "import ensurepip" 2>/dev/null; then
        PY="$(command -v python3)"; return 0
    fi
    if [ -x /home/linuxbrew/.linuxbrew/bin/brew ]; then
        /home/linuxbrew/.linuxbrew/bin/brew install python && PY="${brew_py}" && return 0
    fi
    local HINT="install python3 (with venv/ensurepip)"
    if command -v pacman >/dev/null 2>&1; then HINT="sudo pacman -S python"
    elif command -v rpm-ostree >/dev/null 2>&1; then HINT="rpm-ostree install python3"
    elif command -v dnf >/dev/null 2>&1; then HINT="sudo dnf install python3"
    elif command -v zypper >/dev/null 2>&1; then HINT="sudo zypper install python3"
    elif command -v apt >/dev/null 2>&1; then HINT="sudo apt install python3 python3-venv"
    fi
    echo "ERROR: no usable python3 to build the nile venv — run: ${HINT}"
    return 1
}

function uninstall() {
    echo "Removing nile venv"
    rm -rf "${VENV}"
}

# A venv keeps a link to the Python it was built with. When a system or
# Homebrew update removes that Python, every tool in it fails before printing
# anything, while bin/pip still exists — so a plain "is it there" test never
# rebuilt it, and reinstalling the dependencies changed nothing.
venv_healthy() {
    "${VENV}/bin/python" -c "import nile.cli" >/dev/null 2>&1
}

function install() {
    # nile est installé depuis un clone local (pyproject à patcher) → git requis.
    if ! command -v git >/dev/null 2>&1; then
        echo "ERROR: git manquant (requis pour installer nile) — installe-le via ton gestionnaire de paquets (ex: pacman -S git)"
        return 1
    fi
    pick_python || return 1
    if [ -d "${VENV}" ] && ! "${VENV}/bin/python" -c "import sys" >/dev/null 2>&1; then
        echo "nile venv is broken (its Python is gone) → rebuilding it"
        rm -rf "${VENV}"
    fi
    if [ ! -x "${VENV}/bin/pip" ]; then
        "${PY}" -m venv "${VENV}"
    fi
    "${VENV}/bin/pip" install --require-hashes -r "${REQUIREMENTS}" || return 1
    TMP_SRC=$(mktemp -d)
    if ! { git init -q "${TMP_SRC}/nile" &&
           git -C "${TMP_SRC}/nile" fetch -q --depth 1 "${NILE_REPO}" "${NILE_COMMIT}" &&
           git -C "${TMP_SRC}/nile" checkout -q "${NILE_COMMIT}"; }; then
        echo "ERROR: could not download nile"
        rm -rf "${TMP_SRC}"
        return 1
    fi
    grep -q "tool.setuptools.packages" "${TMP_SRC}/nile/pyproject.toml" || \
        printf '\n[tool.setuptools.packages.find]\ninclude = ["nile*"]\n' >> "${TMP_SRC}/nile/pyproject.toml"
    CC=gcc "${VENV}/bin/pip" install --force-reinstall --no-build-isolation --no-deps "${TMP_SRC}/nile"
    rm -rf "${TMP_SRC}"
    "${VENV}/bin/nile" --version && echo "nile installed OK"
}

function check() {
    # Cheap, offline presence check used by the boot-time auto-provision.
    # Exit 0 = deps present, non-zero = missing (triggers install).
    [ -x "${VENV}/bin/nile" ] && venv_healthy
}

if [ "$1" == "uninstall" ]; then
    echo "Uninstalling dependencies: Amazon extension"
    uninstall
elif [ "$1" == "check" ]; then
    check
else
    echo "Installing dependencies: Amazon extension"
    install
fi
