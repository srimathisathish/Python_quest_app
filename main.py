import json
import os
import random
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

TOTAL_LEVELS = 100
QUESTIONS_PER_LEVEL = 10
PASS_MARK = 8

QUESTION_BANK = [
    {
        "tier": "basics",
        "q": "Python-la output print panna entha function use pannuvom?",
        "options": ["echo()", "print()", "console.log()", "show()"],
        "ans": 1,
        "exp": "print() dhaan screen-la text or values kaatta use panra built-in function."
    },
    {
        "tier": "basics",
        "q": "type(10) enna return pannum?",
        "options": ["<class 'str'>", "<class 'float'>", "<class 'int'>", "<class 'bool'>"],
        "ans": 2,
        "exp": "10 oru whole number (integer), so type(10) -> <class 'int'>."
    },
    {
        "tier": "basics",
        "q": "Mutable (change panna mudiyura) data type edhu?",
        "options": ["tuple", "str", "int", "list"],
        "ans": 3,
        "exp": "List mutable; items add, remove, or change pannalam."
    },
    {
        "tier": "intermediate",
        "q": "Dictionary-la key irukka illaiya-nu safe-ah check panni value edukka method edhu?",
        "options": ["d.fetch()", "d.get()", "d.find()", "d.peek()"],
        "ans": 1,
        "exp": "d.get() key illana KeyError tharadhu; default value or None tharum."
    },
    {
        "tier": "intermediate",
        "q": "List comprehension [x*2 for x in range(3)] output enna?",
        "options": ["[0, 2, 4]", "[2, 4, 6]", "[0, 1, 2]", "(0, 2, 4)"],
        "ans": 0,
        "exp": "0, 1, 2-ah 2-ala multiply panna [0, 2, 4] kidaikkum."
    },
    {
        "tier": "advanced",
        "q": "Generator function value pause panni return panna keyword edhu?",
        "options": ["return", "yield", "emit", "await"],
        "ans": 1,
        "exp": "yield state save panni next() call varumbodhu angirundhu continue pannum."
    },
    {
        "tier": "advanced",
        "q": "Function behavior modify panra wrapper function-ah enna solluvom?",
        "options": ["Iterator", "Decorator", "Mixin", "Namespace"],
        "ans": 1,
        "exp": "Decorator oru function-ah vaangi adhu mela extra logic add pannum."
    },
]


def make_question(level: int) -> dict:
    if level <= 25:
        a, b = random.randint(2, 12), random.randint(2, 9)
        ans_val = a + b
        opts = {ans_val}
        while len(opts) < 4:
            opts.add(ans_val + random.randint(-5, 5))
        opt_list = list(opts)
        random.shuffle(opt_list)
        return {
            "q": f"Python-la {a} + {b} value enna?",
            "options": [str(x) for x in opt_list],
            "ans": opt_list.index(ans_val),
            "exp": f"{a} + {b} = {ans_val}."
        }
    elif level <= 65:
        word = random.choice(["python", "level", "quest", "code"])
        rev = word[::-1]
        opts = list({rev, word, word[:2], word[1:]})
        while len(opts) < 4:
            opts.append(word + "1")
        opts = opts[:4]
        random.shuffle(opts)
        return {
            "q": f'"{word}"[::-1] enna output tharum?',
            "options": opts,
            "ans": opts.index(rev),
            "exp": f"[::-1] string-ah reverse pannum -> '{rev}'."
        }
    else:
        n = random.randint(3, 5)
        ans_list = [i * i for i in range(n)]
        opts = [
            str(ans_list),
            str([i * 2 for i in range(n)]),
            str([i + 1 for i in range(n)]),
            str([0] * n),
        ]
        random.shuffle(opts)
        return {
            "q": f"[i**2 for i in range({n})] output enna?",
            "options": opts,
            "ans": opts.index(str(ans_list)),
            "exp": f"0 to {n-1} squares -> {ans_list}."
        }


class PythonQuestApp(App):
    def build(self):
        self.progress_path = os.path.join(self.user_data_dir, "progress.json")
        self.progress = self.load_progress()
        self.current_level = self.progress["unlocked_level"]
        self.questions = []
        self.q_index = 0
        self.correct_count = 0
        self.earned_points = 0

        self.root_box = BoxLayout(orientation="vertical", padding=16, spacing=10)
        self.show_home()
        return self.root_box

    def load_progress(self):
        if os.path.exists(self.progress_path):
            try:
                with open(self.progress_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "unlocked_level": 1,
            "total_score": 0,
            "badge": None,
            "completed_levels": []
        }

    def save_progress(self):
        os.makedirs(os.path.dirname(self.progress_path), exist_ok=True)
        with open(self.progress_path, "w", encoding="utf-8") as f:
            json.dump(self.progress, f, indent=2)

    def clear_screen(self):
        self.root_box.clear_widgets()

    def show_home(self):
        self.clear_screen()
        badge = self.progress["badge"] or "Not yet (Reach Level 100)"
        info = Label(
            text=(
                f"PYTHON QUEST (100 Levels)\n\n"
                f"Unlocked Level: {self.progress['unlocked_level']}\n"
                f"Total Score: {self.progress['total_score']}\n"
                f"Badge: {badge}"
            ),
            halign="center",
            valign="middle",
            size_hint_y=0.45,
        )
        info.bind(size=info.setter("text_size"))
        self.root_box.add_widget(info)

        play_btn = Button(
            text=f"Play Level {self.progress['unlocked_level']}",
            size_hint_y=0.15,
        )
        play_btn.bind(on_press=lambda *_: self.start_level(self.progress["unlocked_level"]))
        self.root_box.add_widget(play_btn)

        scroll = ScrollView(size_hint_y=0.4)
        grid = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        grid.bind(minimum_height=grid.setter("height"))

        for lvl in range(1, self.progress["unlocked_level"] + 1):
            btn = Button(text=f"Level {lvl}", size_hint_y=None, height=44)
            btn.bind(on_press=lambda _, l=lvl: self.start_level(l))
            grid.add_widget(btn)

        scroll.add_widget(grid)
        self.root_box.add_widget(scroll)

    def start_level(self, level: int):
        self.current_level = level
        pool = list(QUESTION_BANK)
        random.shuffle(pool)
        self.questions = pool[: min(QUESTIONS_PER_LEVEL, len(pool))]
        while len(self.questions) < QUESTIONS_PER_LEVEL:
            self.questions.append(make_question(level))
        random.shuffle(self.questions)
        self.q_index = 0
        self.correct_count = 0
        self.earned_points = 0
        self.show_question()

    def show_question(self):
        self.clear_screen()
        if self.q_index >= QUESTIONS_PER_LEVEL:
            self.show_level_result()
            return

        item = self.questions[self.q_index]
        header = Label(
            text=f"Level {self.current_level} | Q{self.q_index + 1}/{QUESTIONS_PER_LEVEL}",
            size_hint_y=0.12,
        )
        self.root_box.add_widget(header)

        q_label = Label(
            text=item["q"],
            halign="center",
            valign="middle",
            size_hint_y=0.28,
        )
        q_label.bind(size=q_label.setter("text_size"))
        self.root_box.add_widget(q_label)

        for idx, opt in enumerate(item["options"]):
            btn = Button(text=opt, size_hint_y=0.14)
            btn.bind(on_press=lambda _, choice=idx: self.handle_answer(choice, item))
            self.root_box.add_widget(btn)

    def handle_answer(self, choice: int, item: dict):
        self.clear_screen()
        if choice == item["ans"]:
            pts = 10 + (self.current_level // 10)
            self.correct_count += 1
            self.earned_points += pts
            feedback = f"Correct! (+{pts} points)\n\n{item['exp']}"
        else:
            right_ans = item["options"][item["ans"]]
            feedback = f"Wrong!\nCorrect Answer: {right_ans}\n\nExplanation: {item['exp']}"

        fb_label = Label(
            text=feedback,
            halign="center",
            valign="middle",
            size_hint_y=0.75,
        )
        fb_label.bind(size=fb_label.setter("text_size"))
        self.root_box.add_widget(fb_label)

        next_btn = Button(text="Next", size_hint_y=0.25)
        next_btn.bind(on_press=lambda *_: self.advance_question())
        self.root_box.add_widget(next_btn)

    def advance_question(self):
        self.q_index += 1
        self.show_question()

    def show_level_result(self):
        self.clear_screen()
        passed = self.correct_count >= PASS_MARK

        if passed:
            self.progress["total_score"] += self.earned_points
            if self.current_level not in self.progress["completed_levels"]:
                self.progress["completed_levels"].append(self.current_level)
            if self.current_level == TOTAL_LEVELS:
                self.progress["badge"] = "Python Master"
                msg = "Congo! All 100 levels complete! You earned 'Python Master' badge!"
            else:
                if self.current_level + 1 > self.progress["unlocked_level"]:
                    self.progress["unlocked_level"] = self.current_level + 1
                msg = f"Passed ({self.correct_count}/10)! Level {self.current_level + 1} unlocked!"
            self.save_progress()
        else:
            msg = f"Score: {self.correct_count}/10. Minimum {PASS_MARK}/10 venum pass aaga."

        res_label = Label(
            text=f"Level {self.current_level} Result\n\n{msg}\nPoints: +{self.earned_points}",
            halign="center",
            valign="middle",
            size_hint_y=0.6,
        )
        res_label.bind(size=res_label.setter("text_size"))
        self.root_box.add_widget(res_label)

        if not passed:
            retry_btn = Button(text="Retry Level", size_hint_y=0.2)
            retry_btn.bind(on_press=lambda *_: self.start_level(self.current_level))
            self.root_box.add_widget(retry_btn)

        home_btn = Button(text="Home", size_hint_y=0.2)
        home_btn.bind(on_press=lambda *_: self.show_home())
        self.root_box.add_widget(home_btn)


if __name__ == "__main__":
    PythonQuestApp().run()
