# Specula
 
A minimalist, monochrome system monitor for Linux, built with Python and Qt.

## Requirements
 
- Linux (developed and tested on Ubuntu)
- Python 3.10 or newer
 
On Ubuntu, Qt 6 needs a few system libraries:
 
```bash
sudo apt install python3-venv libxcb-cursor0 libegl1 libgl1
```
 
## Installation
 
```bash
git clone https://github.com/luisign/specula.git
cd specula
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```
 
## Running
 
```bash
.venv/bin/python -m specula
```
 
Or, after activating the virtual environment with `source .venv/bin/activate`:
 
```bash
specula
```
 
## Running the tests
 
```bash
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
```
 
The tests run without a display.
 
## Project structure
 
```
src/specula/
├── collectors/   # read data from the system (psutil, /proc)
├── core/         # data models and the background monitor
├── ui/           # window, sidebar, pages and widgets
├── utils/        # formatting and error-handling helpers
├── main.py       # application entry point
└── __main__.py   # enables `python -m specula`
tests/
```
