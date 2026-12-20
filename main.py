from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.clock import Clock
import random

Window.clearcolor = (0.06, 0.07, 0.15, 1)

LEVELS = [
    {"name": "1. Beginner (Easy)", "type": "easy",   "hearts": 5, "target": 10, "color": (0.2, 0.7, 0.4, 1)},
    {"name": "2. Learner",         "type": "normal", "hearts": 4, "target": 12, "color": (0.2, 0.6, 0.8, 1)},
    {"name": "3. Medium",          "type": "medium", "hearts": 3, "target": 15, "color": (0.8, 0.6, 0.2, 1)},
    {"name": "4. Hard",            "type": "hard",   "hearts": 3, "target": 18, "color": (0.9, 0.4, 0.2, 1)},
    {"name": "5. Master (Extreme)", "type": "extreme","hearts": 2, "target": 20, "color": (0.8, 0.2, 0.5, 1)},
]

TIME_LIMIT = 35


class StyledButton(Button):
    def __init__(self, bg_color=(0.2, 0.6, 0.9, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = bg_color


class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=12)

        layout.add_widget(Label(
            text='MULTIPLICATION HERO',
            font_size='28sp', bold=True,
            color=(1, 0.85, 0.2, 1), size_hint=(1, 0.18)
        ))

        layout.add_widget(Label(
            text='Tap the numbers! No keyboard needed.',
            font_size='15sp',
            color=(0.7, 0.8, 1, 1), size_hint=(1, 0.08)
        ))

        for i, lv in enumerate(LEVELS):
            btn = StyledButton(
                text=f"{lv['name']}  |  35s  |  {lv['hearts']} Lives  |  Goal {lv['target']}",
                font_size='16sp',
                size_hint=(1, 0.12),
                bg_color=lv['color']
            )
            btn.bind(on_press=lambda b, idx=i: self.start_level(idx))
            layout.add_widget(btn)

        layout.add_widget(Label(
            text='Faster answers = more points!\nCombo = score multiplier!',
            font_size='14sp',
            color=(0.6, 0.9, 0.6, 1), size_hint=(1, 0.14)
        ))
        self.add_widget(layout)

    def start_level(self, idx):
        game = self.manager.get_screen('game')
        game.start_new_game(idx)
        self.manager.current = 'game'


class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.hearts = 3
        self.target = 10
        self.answered = 0
        self.correct_count = 0
        self.time_limit = TIME_LIMIT
        self.time_left = TIME_LIMIT
        self.game_active = False
        self.user_input = ""

        self.root = BoxLayout(orientation='vertical', padding=10, spacing=8)

        top = BoxLayout(size_hint=(1, 0.08), spacing=10)
        self.score_label = Label(text='Score: 0', font_size='18sp', color=(1, 0.85, 0.2, 1))
        self.combo_label = Label(text='Combo: x1', font_size='18sp', color=(1, 0.5, 0.2, 1))
        self.hearts_label = Label(text='♥♥♥', font_size='18sp', color=(1, 0.3, 0.3, 1))
        top.add_widget(self.score_label)
        top.add_widget(self.combo_label)
        top.add_widget(self.hearts_label)
        self.root.add_widget(top)

        self.time_bar = ProgressBar(max=100, value=100, size_hint=(1, 0.04))
        self.root.add_widget(self.time_bar)

        self.progress_label = Label(
            text='Progress: 0 / 10', font_size='14sp',
            color=(0.7, 1, 0.7, 1), size_hint=(1, 0.05)
        )
        self.root.add_widget(self.progress_label)

        self.question = Label(
            text='', font_size='50sp', bold=True,
            color=(1, 1, 1, 1), size_hint=(1, 0.16)
        )
        self.root.add_widget(self.question)

        self.answer_display = Label(
            text='_', font_size='40sp', bold=True,
            color=(0.4, 0.9, 1, 1), size_hint=(1, 0.1)
        )
        self.root.add_widget(self.answer_display)

        self.message = Label(
            text='', font_size='18sp', bold=True,
            color=(1, 1, 0.5, 1), size_hint=(1, 0.06)
        )
        self.root.add_widget(self.message)

        numpad = GridLayout(cols=3, spacing=8, size_hint=(1, 0.43))
        buttons = [
            ('1', (0.2, 0.3, 0.5, 1)), ('2', (0.2, 0.3, 0.5, 1)), ('3', (0.2, 0.3, 0.5, 1)),
            ('4', (0.2, 0.3, 0.5, 1)), ('5', (0.2, 0.3, 0.5, 1)), ('6', (0.2, 0.3, 0.5, 1)),
            ('7', (0.2, 0.3, 0.5, 1)), ('8', (0.2, 0.3, 0.5, 1)), ('9', (0.2, 0.3, 0.5, 1)),
            ('C', (0.7, 0.3, 0.3, 1)), ('0', (0.2, 0.3, 0.5, 1)), ('OK', (0.2, 0.7, 0.3, 1)),
        ]
        for txt, col in buttons:
            b = StyledButton(text=txt, font_size='26sp', bold=True, bg_color=col)
            if txt == 'C':
                b.bind(on_press=self.clear_input)
            elif txt == 'OK':
                b.bind(on_press=self.submit_answer)
            else:
                b.bind(on_press=lambda btn, digit=txt: self.press_digit(digit))
            numpad.add_widget(b)
        self.root.add_widget(numpad)

        bottom = BoxLayout(size_hint=(1, 0.08), spacing=8)
        skip = StyledButton(text='Skip', font_size='18sp', bg_color=(0.7, 0.5, 0.2, 1))
        skip.bind(on_press=self.skip_question)
        bottom.add_widget(skip)
        back = StyledButton(text='Menu', font_size='18sp', bg_color=(0.5, 0.2, 0.2, 1))
        back.bind(on_press=self.go_menu)
        bottom.add_widget(back)
        self.root.add_widget(bottom)

        self.add_widget(self.root)

    def press_digit(self, digit):
        if not self.game_active:
            return
        if len(self.user_input) < 4:
            self.user_input += digit
            self.answer_display.text = self.user_input

    def clear_input(self, *args):
        if not self.game_active:
            return
        self.user_input = ""
        self.answer_display.text = '_'

    def start_new_game(self, level_idx):
        lv = LEVELS[level_idx]
        self.level_name = lv['name']
        self.level_type = lv['type']
        self.time_limit = TIME_LIMIT
        self.hearts = lv['hearts']
        self.target = lv['target']
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.answered = 0
        self.correct_count = 0
        self.game_active = True
        self.user_input = ""

        self.update_ui()
        self.message.text = f"Level: {self.level_name}"
        self.message.color = (1, 0.85, 0.2, 1)

        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        self.new_question()

    def generate_numbers(self):
        t = self.level_type
        if t == "easy":
            self.a = random.randint(1, 5)
            self.b = random.randint(1, 5)
        elif t == "normal":
            self.a = random.randint(2, 9)
            self.b = random.randint(2, 9)
        elif t == "medium":
            self.a = random.randint(2, 9)
            self.b = random.randint(2, 12)
        elif t == "hard":
            if random.random() < 0.5:
                self.a = random.randint(10, 19)
                self.b = random.randint(2, 9)
            else:
                self.a = random.randint(2, 9)
                self.b = random.randint(10, 19)
        else:
            self.a = random.randint(11, 19)
            self.b = random.randint(11, 19)

    def new_question(self):
        if not self.game_active:
            return
        self.generate_numbers()
        self.correct = self.a * self.b
        self.question.text = f"{self.a} × {self.b} = ?"
        self.user_input = ""
        self.answer_display.text = '_'

        self.question.opacity = 0
        Animation(opacity=1, duration=0.2).start(self.question)

        self.time_left = self.time_limit
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        self.timer_event = Clock.schedule_interval(self.tick_timer, 0.1)

    def tick_timer(self, dt):
        if not self.game_active:
            return False
        self.time_left -= dt
        pct = max(0, self.time_left / self.time_limit) * 100
        self.time_bar.value = pct
        if self.time_left <= 0:
            self.timer_event.cancel()
            self.timeout()
            return False
        return True

    def timeout(self):
        self.combo = 0
        self.hearts -= 1
        self.answered += 1
        self.message.text = f"Time's up! Answer: {self.correct}"
        self.message.color = (1, 0.4, 0.4, 1)
        self.shake_question()
        self.update_ui()
        if self.hearts <= 0:
            self.game_over()
        else:
            Clock.schedule_once(lambda dt: self.new_question(), 1.2)

    def submit_answer(self, *args):
        if not self.game_active:
            return
        if not self.user_input:
            return
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()

        try:
            user = int(self.user_input)
        except ValueError:
            self.message.text = "Enter a valid number!"
            self.message.color = (1, 0.4, 0.4, 1)
            self.new_question()
            return

        self.answered += 1
        if user == self.correct:
            self.correct_count += 1
            self.combo += 1
            if self.combo > self.max_combo:
                self.max_combo = self.combo
            speed_bonus = int((self.time_left / self.time_limit) * 15)
            combo_mult = 1 + (self.combo - 1) * 0.5
            points = int((10 + speed_bonus) * combo_mult)
            self.score += points
            if self.combo >= 5:
                self.message.text = f"AMAZING! Combo x{self.combo}  +{points}"
                self.message.color = (1, 0.2, 0.9, 1)
            elif self.combo >= 3:
                self.message.text = f"GREAT! Combo x{self.combo}  +{points}"
                self.message.color = (1, 0.5, 0.1, 1)
            elif self.combo >= 2:
                self.message.text = f"NICE! Combo x{self.combo}  +{points}"
                self.message.color = (0.4, 1, 0.4, 1)
            else:
                self.message.text = f"Correct!  +{points}"
                self.message.color = (0.4, 1, 0.4, 1)
            self.pop_question()
        else:
            self.combo = 0
            self.hearts -= 1
            self.message.text = f"Wrong! Answer: {self.correct}"
            self.message.color = (1, 0.3, 0.3, 1)
            self.shake_question()

        self.update_ui()
        if self.hearts <= 0:
            Clock.schedule_once(lambda dt: self.game_over(), 1.2)
        elif self.correct_count >= self.target:
            Clock.schedule_once(lambda dt: self.level_complete(), 1.2)
        else:
            Clock.schedule_once(lambda dt: self.new_question(), 1.0)

    def skip_question(self, *args):
        if not self.game_active:
            return
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        self.combo = 0
        self.answered += 1
        self.message.text = f"Skipped! Answer: {self.correct}"
        self.message.color = (1, 0.8, 0.3, 1)
        self.update_ui()
        Clock.schedule_once(lambda dt: self.new_question(), 1.0)

    def pop_question(self):
        self.question.color = (0.3, 1, 0.3, 1)
        anim = Animation(font_size=68, duration=0.15) + Animation(font_size=50, duration=0.15)
        anim.start(self.question)
        Clock.schedule_once(lambda dt: setattr(self.question, 'color', (1, 1, 1, 1)), 0.4)

    def shake_question(self):
        orig_x = self.question.x
        anim = Animation(x=orig_x - 10, duration=0.05)
        anim += Animation(x=orig_x + 10, duration=0.05)
        anim += Animation(x=orig_x - 8, duration=0.05)
        anim += Animation(x=orig_x + 8, duration=0.05)
        anim += Animation(x=orig_x, duration=0.05)
        anim.start(self.question)
        self.question.color = (1, 0.3, 0.3, 1)
        Clock.schedule_once(lambda dt: setattr(self.question, 'color', (1, 1, 1, 1)), 0.5)

    def update_ui(self):
        self.score_label.text = f"Score: {self.score}"
        self.combo_label.text = f"Combo: x{max(1, self.combo)}"
        self.hearts_label.text = '♥' * max(0, self.hearts) + '♡' * max(0, 3 - self.hearts)
        self.progress_label.text = f"Progress: {self.correct_count} / {self.target}"

    def game_over(self):
        self.game_active = False
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        result = self.manager.get_screen('result')
        result.show_result(False, self.score, self.correct_count, self.answered, self.max_combo, self.level_name)
        self.manager.current = 'result'

    def level_complete(self):
        self.game_active = False
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        result = self.manager.get_screen('result')
        result.show_result(True, self.score, self.correct_count, self.answered, self.max_combo, self.level_name)
        self.manager.current = 'result'

    def go_menu(self, *args):
        self.game_active = False
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
        self.manager.current = 'menu'


class ResultScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=30, spacing=15)
        self.add_widget(self.layout)

    def show_result(self, win, score, correct, total, max_combo, level):
        self.layout.clear_widgets()
        if win:
            title_txt = "YOU WIN!"
            title_color = (1, 0.85, 0.2, 1)
        else:
            title_txt = "GAME OVER"
            title_color = (1, 0.4, 0.4, 1)

        self.layout.add_widget(Label(
            text=title_txt, font_size='32sp', bold=True,
            color=title_color, size_hint=(1, 0.15)
        ))
        self.layout.add_widget(Label(
            text=f"Level: {level}", font_size='18sp',
            color=(0.7, 0.8, 1, 1), size_hint=(1, 0.08)
        ))

        accuracy = (correct / total * 100) if total > 0 else 0
        stats = (f"Final Score: {score}\n"
                 f"Correct: {correct} / {total}\n"
                 f"Accuracy: {accuracy:.1f}%\n"
                 f"Max Combo: x{max_combo}")
        self.layout.add_widget(Label(
            text=stats, font_size='18sp',
            color=(1, 1, 1, 1), size_hint=(1, 0.35)
        ))

        if accuracy >= 90:
            rank = "MASTER OF MULTIPLICATION!"
        elif accuracy >= 75:
            rank = "Very Well Done!"
        elif accuracy >= 50:
            rank = "Good Effort!"
        else:
            rank = "Keep Practicing!"

        self.layout.add_widget(Label(
            text=rank, font_size='20sp',
            color=(1, 0.8, 0.4, 1), size_hint=(1, 0.1)
        ))

        btns = BoxLayout(size_hint=(1, 0.15), spacing=10)
        again = StyledButton(text='Play Again', font_size='20sp', bg_color=(0.2, 0.7, 0.3, 1))
        again.bind(on_press=self.play_again)
        btns.add_widget(again)
        menu = StyledButton(text='Menu', font_size='20sp', bg_color=(0.3, 0.4, 0.8, 1))
        menu.bind(on_press=self.go_menu)
        btns.add_widget(menu)
        self.layout.add_widget(btns)

    def play_again(self, *args):
        game = self.manager.get_screen('game')
        game.start_new_game(0)
        self.manager.current = 'game'

    def go_menu(self, *args):
        self.manager.current = 'menu'


class MathGameApp(App):
    def build(self):
        self.title = 'Multiplication Hero'
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(ResultScreen(name='result'))
        return sm


if __name__ == '__main__':
    MathGameApp().run()
