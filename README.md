# Scientific Calculator

A dark-themed scientific calculator built with **Python** and **Tkinter**. It works with both mouse clicks and the keyboard, and it needs no external libraries.

<!-- After you upload a screenshot, remove this comment line and the closing line to show it:
![Scientific Calculator screenshot](screenshot.png)
-->

## Features

- Basic maths: `+  -  ×  ÷`, brackets and `%`
- Scientific functions: `sin`, `cos`, `tan` (degree mode), `log`, `ln`, `√`, `x²`, `xʸ`, `n!`
- Constants: `π` and `e`
- Type with the keyboard or click the buttons (both work together)
- Smart backspace: removes a whole token like `sin(` in one press
- Answer chaining: press an operator after `=` to keep calculating with the result
- Input validation:
  - a new operator replaces the previous one (`4+` then `÷` becomes `4÷`)
  - only one decimal point per number
  - `x²`, `xʸ` and `%` need a number before them
- Trailing operators are ignored and open brackets are closed automatically on `=`
- Clear error messages (for example `Cannot divide by 0`) without losing what you typed
- Dark theme with hover effects and a large display

## Requirements

- Python 3.8 or newer
- Tkinter (included with the standard Python installer on Windows and macOS)

No `pip install` is needed.

## How to run

```bash
git clone https://github.com/akshay123tak-debug/Scientific-Calculator.git
cd Scientific-Calculator
python calculator_main.py
```

If `python` does not work, try `python3 calculator_main.py` or `py calculator_main.py`.

## Keyboard shortcuts

| Key | Action |
|---|---|
| `0-9`, `.`, `+ - * /`, `( )`, `%` | Type into the expression |
| `Enter` or `=` | Calculate |
| `Backspace` | Delete the last character (or a whole `sin(`) |
| `Esc` or `Delete` | Clear everything |
| `^` | Power (`xʸ`) |
| `p` | Insert π |

## Files in this repository

| File | Description |
|---|---|
| `calculator_main.py` | The whole application |
| `Scientific_Calculator_Presentation.pptx` | Presentation about how the project was built, the problems faced and what was learned |
| `README.md` | This file |

## How it works

- **Class-based design:** the `Calculator` class holds the UI and the logic. Buttons are generated from a layout list with nested loops.
- **Safe `eval()`:** the expression is calculated with `eval()`, but built-in functions are blocked and only a whitelist of names (`sqrt`, `sin`, `pi`, ...) is available.
- **Degree mode:** `sin`, `cos` and `tan` use small wrapper functions that convert degrees to radians first, so `sin(30) = 0.5`.
- **Display vs. real expression:** the screen shows `×` and `÷`, while the expression used for calculation uses `*` and `/`.
- **One input path:** button clicks and key presses both go through the same `press()` method, so validation rules apply to both.

## What I learned

Classes and `self`, nested loops with `enumerate`, `lambda` default arguments, `try / except`, dictionaries, restricted `eval()`, event binding (`<Key>`, `<Enter>`, `<Leave>`), regular expressions (`re`) and string methods.

## Possible improvements

- Calculation history panel
- `Ans` button and memory keys (`MC`, `MR`, `M+`, `M-`)
- Implicit multiplication such as `2π` and `5sin(30)`
- Replace `eval()` with a custom expression parser
- Light / dark theme toggle
- Unit tests

## Author

**Akshay Tak** — WordPress / PHP developer, learning Python through this project.
