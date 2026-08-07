#!/bin/bash

cat assets/lwsc.ascii

echo "=================="
echo "= Launching LWSC ="
echo "=================="

if ! [ -d "env" ]; then
    echo "[INFO] venv not found. Creating one..."
    python3 -m venv env
    if [ $? -ne 0 ]; then
        echo "[KO] python3-venv is not installed."
        echo "On Debian/Ubuntu, run : sudo apt install python3-venv"
        exit 1
    fi
    echo "[OK] venv created."

    echo "[INFO] Installing requirements from requirements.txt..."
    ./env/bin/pip install --upgrade pip
    ./env/bin/pip install -r requirements.txt
    echo "[OK] Rquirements installed."
fi

echo "[INFO] Starting LWSC..."
if [ "$XDG_SESSION_TYPE" = "wayland" ]; then
    echo "Wayland detected : activating XWayland compatibility."
    GDK_BACKEND=x11 ./env/bin/python lwsc.py
else
    ./env/bin/python lwsc.py
fi