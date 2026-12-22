import tkinter as tk
import math
import re


# ---------------------------------------------------------------
# Trigonometry helpers
# math.sin/cos/tan expect RADIANS, but people think in DEGREES.
# These wrappers convert degrees to radians first, so sin(30) = 0.5
# ---------------------------------------------------------------
def sin_deg(x):
    return math.sin(math.radians(x))


def cos_deg(x):
    return math.cos(math.radians(x))


def tan_deg(x):
    return math.tan(math.radians(x))


# ---------------------------------------------------------------
# Colours (one place to change the whole theme)
# Each style is: (normal background, text colour, hover background)
# ---------------------------------------------------------------
WINDOW_BG = "#1b1b27"
DISPLAY_BG = "#12121b"

STYLES = {
    "num":   ("#2c2c40", "#f4f4fa", "#3a3a54"),   # digits and dot
    "sci":   ("#232333", "#9aa0c8", "#2f2f45"),   # sin, cos, log, pi ...
    "fn":    ("#262636", "#b9a8ff", "#33334a"),   # brackets, %, square root
    "op":    ("#5b43d6", "#ffffff", "#6f58e6"),   # + - x /
    "clear": ("#3a2530", "#ff8a8a", "#4d2f3d"),   # C and backspace
    "eq":    ("#1fbf9b", "#06241d", "#34d3af"),   # equals
}

# Which button text belongs to which style.
# Anything not listed here is treated as a normal "num" button.
STYLE_OF = {}
for _key in ["C", "⌫"]:
    STYLE_OF[_key] = "clear"
for _key in ["(", ")", "%", "√"]:
    STYLE_OF[_key] = "fn"
for _key in ["sin", "cos", "tan", "log", "ln", "π", "e", "n!", "xʸ", "x²"]:
    STYLE_OF[_key] = "sci"
for _key in ["÷", "×", "−", "+"]:
    STYLE_OF[_key] = "op"
STYLE_OF["="] = "eq"


class Calculator:
    def __init__(self, master):
        self.master = master
        self.master.title("Scientific Calculator")
        self.master.geometry("380x560")
        self.master.minsize(340, 520)
        self.master.configure(bg=WINDOW_BG)

        # The raw expression that Python's eval() will calculate, e.g. "5+3*2"
        self.expr = ""

        # True right after "=" was pressed. Used so that:
        #   - typing a digit starts a NEW calculation
        #   - typing an operator CONTINUES from the last answer
        self.just_evaluated = False

        # eval() is only allowed to see these names (safer than full eval)
        self.safe = {
            "sqrt": math.sqrt,
            "sin": sin_deg,
            "cos": cos_deg,
            "tan": tan_deg,
            "log": math.log10,        # log base 10
            "ln": math.log,           # natural log
            "fact": math.factorial,
            "pi": math.pi,
            "e": math.e,
        }

        # Button text -> text that goes into the expression.
        # Example: the button shows "√" but eval needs "sqrt("
        self.insert_map = {
            "÷": "/",
            "×": "*",
            "−": "-",
            "√": "sqrt(",
            "π": "pi",
            "x²": "**2",
            "xʸ": "**",
            "n!": "fact(",
            "sin": "sin(",
            "cos": "cos(",
            "tan": "tan(",
            "log": "log(",
            "ln": "ln(",
            "%": "/100",
        }

        # Keys that CONTINUE from the previous answer instead of starting fresh
        self.continue_keys = {"+", "-", "*", "/", "÷", "×", "−", "xʸ", "x²", "%"}

        # Pieces of text that backspace removes in one go (not letter by letter)
        self.tokens = ("sqrt(", "sin(", "cos(", "tan(", "log(", "ln(", "fact(", "pi", "**")

        self.create_widgets()
        self.bind_keyboard()

    # -----------------------------------------------------------
    # UI building
    # -----------------------------------------------------------
    def create_widgets(self):
        # ---- Display area (small history line + big result line) ----
        display_frame = tk.Frame(self.master, bg=DISPLAY_BG)
        display_frame.grid(row=0, column=0, columnspan=5, sticky="ew", padx=12, pady=(12, 8))
        display_frame.columnconfigure(0, weight=1)

        # Small grey line: shows the previous expression, e.g. "2+3 ="
        self.history_label = tk.Label(display_frame, text="", anchor="e",
                                      bg=DISPLAY_BG, fg="#6f7490",
                                      font=("Segoe UI", 12))
        self.history_label.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 0))

        # Big white line: shows what you are typing, or the result
        self.result_label = tk.Label(display_frame, text="0", anchor="e",
                                     bg=DISPLAY_BG, fg="#f4f4fa",
                                     font=("Segoe UI", 32))
        self.result_label.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))

        # ---- Button layout ----
        # Each row is a list. A plain string is a normal button (1 column wide).
        # A tuple like ("0", 3) means: button text "0", 3 columns wide.
        layout = [
            ["C", "⌫", "(", ")", "%"],
            ["sin", "cos", "tan", "log", "ln"],
            ["π", "e", "n!", "xʸ", "x²"],
            ["7", "8", "9", "÷", "√"],
            ["4", "5", "6", "×", "−"],
            ["1", "2", "3", "+", "."],
            [("0", 3), ("=", 2)],
        ]

        # Make all 5 columns the same width and let rows stretch with the window
        for col in range(5):
            self.master.columnconfigure(col, weight=1, uniform="col")
        for row in range(1, len(layout) + 1):
            self.master.rowconfigure(row, weight=1)

        # ---- Create the buttons with loops ----
        for r, row in enumerate(layout):
            col = 0  # the column where the next button will be placed
            for item in row:
                # Split an item into (text, span); plain strings span 1 column
                if isinstance(item, tuple):
                    text, span = item
                else:
                    text, span = item, 1

                # Decide which method this button calls
                if text == "=":
                    command = self.equal
                elif text == "C":
                    command = self.clear
                elif text == "⌫":
                    command = self.backspace
                else:
                    # k=text "locks" the current value for this button.
                    # Without it, every button would use the LAST value of text.
                    command = lambda k=text: self.press(k)

                self.make_button(text, command, row=r + 1, column=col, span=span)
                col += span

    def make_button(self, text, command, row, column, span):
        """Create one styled button with a hover effect and place it on the grid."""
        bg, fg, hover = STYLES[STYLE_OF.get(text, "num")]

        btn = tk.Button(self.master, text=text, command=command,
                        bg=bg, fg=fg,
                        activebackground=hover, activeforeground=fg,  # colour while clicking
                        relief="flat", bd=0,
                        font=("Segoe UI", 14),
                        takefocus=0,   # buttons must not steal keyboard focus
                        cursor="hand2")
        btn.grid(row=row, column=column, columnspan=span,
                 sticky="nsew", padx=4, pady=4)

        # Hover effect: lighter colour when the mouse is over the button
        btn.bind("<Enter>", lambda e, b=btn, c=hover: b.config(bg=c))
        btn.bind("<Leave>", lambda e, b=btn, c=bg: b.config(bg=c))

    # -----------------------------------------------------------
    # Keyboard support
    # -----------------------------------------------------------
    def bind_keyboard(self):
        # "<Key>" fires for every key pressed while the window is active
        self.master.bind("<Key>", self.on_key)
        # Make sure the window itself receives the key presses
        self.master.focus_set()

    def on_key(self, event):
        key = event.keysym    # key name, e.g. "Return", "BackSpace", "5"
        char = event.char     # the character typed, e.g. "5", "+", ""

        # ----- Special keys (checked by name) -----
        if key in ("Return", "KP_Enter"):          # Enter or numpad Enter
            self.equal()
        elif key == "BackSpace":
            self.backspace()
        elif key in ("Escape", "Delete"):          # Esc or Delete clears everything
            self.clear()

        # ----- Normal characters (checked by character) -----
        # "char and ..." avoids a bug: an empty string is "in" every string
        elif char and char in "0123456789.+-*/()%":
            self.press(char)
        elif char == "=":
            self.equal()
        elif char == "^":                          # ^ means power
            self.press("xʸ")
        elif char.lower() == "p":                  # p types pi
            self.press("π")

    # -----------------------------------------------------------
    # Calculator logic
    # -----------------------------------------------------------
    def press(self, key):
        """Add a button/keyboard key to the expression, but only if it is valid."""
        # The text that would really go into the expression ("÷" becomes "/")
        text = self.insert_map.get(key, key)

        # After "=": a digit starts a new calculation, an operator continues it
        if self.just_evaluated and key not in self.continue_keys:
            self.expr = ""
        self.just_evaluated = False
        self.set_history("")          # remove old result/error text

        last = self.expr[-1:]         # last character ("" if expr is empty)

        # ---- Rule 1: + - * /  ----
        if text in ("+", "-", "*", "/"):
            # Replace operator(s) already at the end: "4+" then "÷" -> "4/"
            self.expr = self.expr.rstrip("+-*/")
            # At the start (or after "("), only a minus sign is allowed
            # because it makes a negative number: "-5" or "(-5"
            if (self.expr == "" or self.expr.endswith("(")) and text != "-":
                return

        # ---- Rule 2: x^y, x² and % need a number BEFORE them ----
        elif key in ("xʸ", "x²", "%"):
            # "not last" is checked first because "" counts as "in" any string
            if not last or last not in "0123456789)ie":
                return

        # ---- Rule 3: only one decimal point per number ----
        elif text == ".":
            # Split at operators/brackets; the last piece is the current number
            current = re.split(r"[+\-*/()]", self.expr)[-1]
            if "." in current:
                return                # this number already has a dot
            if current == "":
                text = "0."           # "." at the start of a number -> "0."

        self.expr += text
        self.update_display()

    def equal(self):
        """Calculate the expression and show the result."""
        if not self.expr:
            return  # nothing to calculate

        # Clean the expression first:
        # 1. remove operators at the end:  "3+4+"  ->  "3+4"
        expression = self.expr.rstrip("+-*/")
        if not expression:
            return
        # 2. close brackets the user forgot:  "(2+3"  ->  "(2+3)"
        expression += ")" * (expression.count("(") - expression.count(")"))

        try:
            result = eval(expression, {"__builtins__": {}}, self.safe)

            if not isinstance(result, (int, float)):
                raise ValueError("not a real number")

            if isinstance(result, float):
                result = round(result, 10)
                if result == int(result):
                    result = int(result)

            self.expr = str(result)
            self.just_evaluated = True
            self.set_history(self.pretty(expression) + " =")
            self.update_display()

        except ZeroDivisionError:
            self.show_error("Cannot divide by 0")
        except Exception:
            self.show_error("Error")

    def clear(self):
        """Reset everything."""
        self.expr = ""
        self.just_evaluated = False
        self.history_label.config(text="")
        self.update_display()

    def backspace(self):
        """Remove the last character, or a whole token like 'sqrt(' at once."""
        self.just_evaluated = False

        for token in self.tokens:
            if self.expr.endswith(token):
                self.expr = self.expr[:-len(token)]
                break
        else:
            # for-else: this runs only if the loop did NOT hit "break"
            # (so the end was a normal character)
            self.expr = self.expr[:-1]

        self.update_display()

    def show_error(self, message):
        """Show the error on the small line but KEEP the expression,
        so the user can fix it with backspace."""
        self.set_history(message, error=True)
        self.just_evaluated = False
        
    def set_history(self, text, error=False):
        """Show text on the small top line (red for errors, grey otherwise)."""
        colour = "#ff8a8a" if error else "#6f7490"
        self.history_label.config(text=text, fg=colour)

    # -----------------------------------------------------------
    # Display helpers
    # -----------------------------------------------------------
    def pretty(self, expression):
        """Make the raw expression look nice on screen (display only).
        The real expression used for calculation is not changed."""
        return (expression
                .replace("**", "^")     # must be first, before "*" is replaced
                .replace("*", "×")
                .replace("/", "÷")
                .replace("-", "−")
                .replace("sqrt(", "√(")
                .replace("pi", "π")
                .replace("fact(", "n!("))

    def update_display(self):
        """Refresh the big line from the current expression."""
        self.set_result_text(self.pretty(self.expr) or "0")

    def set_result_text(self, text):
        """Show text on the big line and shrink the font for long text."""
        if len(text) <= 12:
            size = 32
        elif len(text) <= 20:
            size = 22
        else:
            size = 16
        self.result_label.config(text=text, font=("Segoe UI", size))


# This block runs only when the file is started directly
# (not when it is imported from another file)
if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()