#!/bin/sh
# Testumgebung mit den Paketversionen, die Home Assistant selbst vorgibt
set -e
pip install -q pytest-homeassistant-custom-component
grenzen=$(python -c "import importlib.util as u; print(u.find_spec('homeassistant').submodule_search_locations[0] + '/package_constraints.txt')")
pip install -q -c "$grenzen" home-assistant-frontend habluetooth
