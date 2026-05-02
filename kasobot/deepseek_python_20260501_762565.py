import tkinter as tk
from tkinter import ttk
import pyautogui
import random
import math
import threading
import time
import speech_recognition as sr
import pyttsx3
import requests
import webbrowser
import datetime
from PIL import Image, ImageDraw, ImageTk
import pygame
import tempfile
from gtts import gTTS
import os

class KasoRobot:
    def __init__(self):
        # Создание окна
        self.window = tk.Tk()
        self.window.title("Касо - Робот-помощник")
        self.window.overrideredirect(True)  # Убираем рамку окна
        self.window.attributes('-topmost', True)  # Всегда поверх
        self.window.attributes('-transparentcolor', 'white')  # Прозрачный фон
        
        # Размеры робота
        self.width = 120
        self.height = 140
        
        # Позиция на экране
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        self.x = screen_width // 2 - self.width // 2
        self.y = screen_height - 200
        
        # Движение
        self.vx = 0  # Скорость по X
        self.vy = 0  # Скорость по Y
        self.is_moving = False
        self.is_talking = False
        self.animation_id = None
        
        # Настройка окна
        self.window.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        self.window.configure(bg='white')
        
        # Создание холста для рисования робота
        self.canvas = tk.Canvas(self.window, width=self.width, height=self.height, 
                                bg='white', highlightthickness=0)
        self.canvas.pack()
        
        # Отрисовка робота
        self.draw_robot()
        
        # Привязка событий
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<Button-3>", self.show_menu)
        self.window.bind("<Enter>", self.on_hover)
        self.window.bind("<Leave>", self.on_leave)
        
        # Голосовой помощник
        self.setup_voice_assistant()
        
        # Анимация движения
        self.start_idle_animation()
        
        # Запуск голосового помощника в отдельном потоке
        self.voice_thread = threading.Thread(target=self.voice_loop, daemon=True)
        self.voice_thread.start()
        
        # Запуск GUI
        self.window.mainloop()
    
    def draw_robot(self, emotion="neutral"):
        """Отрисовка робота-андроида"""
        self.canvas.delete("all")
        
        # Очистка от фона
        self.canvas.create_rectangle(0, 0, self.width, self.height, fill='white', outline='')
        
        # Голова (круглая)
        head_x = self.width // 2
        head_y = 40
        head_r = 35
        
        # Тело (прямоугольник)
        body_x1 = head_x - 25
        body_y1 = head_y + 25
        body_x2 = head_x + 25
        body_y2 = body_y1 + 50
        
        # Антенна
        self.canvas.create_line(head_x, head_y - 30, head_x, head_y - 10, 
                                width=3, fill='gray')
        self.canvas.create_oval(head_x - 3, head_y - 35, head_x + 3, head_y - 29, 
                                fill='red', outline='')
        
        # Голова
        self.canvas.create_oval(head_x - head_r, head_y - head_r, 
                                head_x + head_r, head_y + head_r, 
                                fill='#C0C0C0', outline='#808080', width=2)
        
        # Глаза
        eye_y = head_y - 10
        if emotion == "happy":
            # Веселые глаза (дуги)
            self.canvas.create_arc(head_x - 20, eye_y - 8, head_x - 5, eye_y + 8,
                                   start=0, extent=-180, fill='black')
            self.canvas.create_arc(head_x + 5, eye_y - 8, head_x + 20, eye_y + 8,
                                   start=0, extent=-180, fill='black')
        elif emotion == "sad":
            # Грустные глаза
            self.canvas.create_arc(head_x - 20, eye_y - 8, head_x - 5, eye_y + 8,
                                   start=0, extent=180, fill='black')
            self.canvas.create_arc(head_x + 5, eye_y - 8, head_x + 20, eye_y + 8,
                                   start=0, extent=180, fill='black')
        else:
            # Обычные глаза
            self.canvas.create_oval(head_x - 18, eye_y - 6, head_x - 8, eye_y + 4, 
                                    fill='white', outline='black')
            self.canvas.create_oval(head_x - 15, eye_y - 4, head_x - 11, eye_y, 
                                    fill='black')
            self.canvas.create_oval(head_x + 8, eye_y - 6, head_x + 18, eye_y + 4, 
                                    fill='white', outline='black')
            self.canvas.create_oval(head_x + 11, eye_y - 4, head_x + 15, eye_y, 
                                    fill='black')
        
        # Рот (светодиодная полоска)
        if self.is_talking:
            # Открытый рот (разговаривает)
            self.canvas.create_rectangle(head_x - 15, head_y + 10, 
                                        head_x + 15, head_y + 20,
                                        fill='#FF4444', outline='#CC0000', width=2)
            # Язык
            self.canvas.create_rectangle(head_x - 5, head_y + 15, 
                                        head_x + 5, head_y + 20,
                                        fill='#FF8888', outline='')
        else:
            # Закрытый рот (линия)
            self.canvas.create_line(head_x - 15, head_y + 15, 
                                   head_x + 15, head_y + 15,
                                   fill='#CC0000', width=3)
        
        # Тело
        self.canvas.create_rectangle(body_x1, body_y1, body_x2, body_y2,
                                     fill='#A0A0A0', outline='#808080', width=2)
        
        # Кнопки на теле
        self.canvas.create_oval(body_x1 + 5, body_y1 + 10, body_x1 + 15, body_y1 + 20,
                                fill='#00FF00', outline='')
        self.canvas.create_oval(body_x2 - 15, body_y1 + 10, body_x2 - 5, body_y1 + 20,
                                fill='#FF0000', outline='')
        
        # Руки
        arm_y = body_y1 + 20
        # Левая рука
        self.canvas.create_line(body_x1 - 15, arm_y, body_x1, arm_y + 10,
                                width=6, fill='#909090', capstyle='round')
        # Правая рука
        self.canvas.create_line(body_x2 + 15, arm_y, body_x2, arm_y + 10,
                                width=6, fill='#909090', capstyle='round')
        
        # Ноги
        leg_y = body_y2
        # Левая нога
        self.canvas.create_line(body_x1 + 5, leg_y, body_x1, leg_y + 15,
                                width=6, fill='#909090', capstyle='round')
        # Правая нога
        self.canvas.create_line(body_x2 - 5, leg_y, body_x2, leg_y + 15,
                                width=6, fill='#909090', capstyle='round')
        
        # Индикатор работы
        if self.is_moving:
            self.canvas.create_oval(head_x - 5, head_y + 25, head_x + 5, head_y + 35,
                                    fill='#00FF00', outline='')
    
    def start_idle_animation(self):
        """Анимация бездействия (легкое покачивание)"""
        def idle():
            if not self.is_moving and not self.is_talking:
                # Плавное изменение цвета индикатора
                for i in range(3):
                    self.draw_robot("neutral")
                    self.window.update()
                    time.sleep(0.5)
                    self.draw_robot("happy")
                    self.window.update()
                    time.sleep(0.5)
            self.animation_id = self.window.after(3000, idle)
        
        self.animation_id = self.window.after(3000, idle)
    
    def start_drag(self, event):
        """Начало перетаскивания мышью"""
        self.drag_x = event.x
        self.drag_y = event.y
    
    def on_drag(self, event):
        """Перетаскивание робота"""
        x = self.window.winfo_x() + event.x - self.drag_x
        y = self.window.winfo_y() + event.y - self.drag_y
        self.window.geometry(f"+{x}+{y}")
        self.x, self.y = x, y
    
    def move_to(self, target_x, target_y, duration=1):
        """Плавное перемещение робота в указанную позицию"""
        start_x, start_y = self.x, self.y
        steps = 60
        dx = (target_x - start_x) / steps
        dy = (target_y - start_y) / steps
        
        self.is_moving = True
        self.draw_robot("happy")
        
        def step(step=0):
            if step < steps:
                new_x = start_x + dx * step
                new_y = start_y + dy * step
                self.window.geometry(f"+{int(new_x)}+{int(new_y)}")
                self.x, self.y = int(new_x), int(new_y)
                self.window.after(int(duration * 1000 / steps), lambda: step(step + 1))
            else:
                self.is_moving = False
                self.draw_robot("neutral")
        
        step()
    
    def walk_random(self):
        """Случайное перемещение по экрану"""
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        target_x = random.randint(50, screen_width - self.width - 50)
        target_y = random.randint(50, screen_height - self.height - 50)
        
        self.move_to(target_x, target_y, duration=random.uniform(1, 3))
        self.window.after(random.randint(5000, 10000), self.walk_random)
    
    def show_menu(self, event):
        """Контекстное меню"""
        menu = tk.Menu(self.window, tearoff=0)
        menu.add_command(label="Сказать привет", command=lambda: self.speak("Привет! Я Касо!"))
        menu.add_command(label="Рассказать шутку", command=lambda: self.speak(self.get_joke()))
        menu.add_command(label="Показать время", command=lambda: self.speak(f"Сейчас {datetime.datetime.now().strftime('%H:%M')}"))
        menu.add_separator()
        menu.add_command(label="Начать бродить", command=self.walk_random)
        menu.add_command(label="Остановиться", command=lambda: setattr(self, 'is_moving', False))
        menu.add_separator()
        menu.add_command(label="Закрыть Касо", command=self.window.quit)
        menu.post(event.x_root, event.y_root)
    
    def on_hover(self, event):
        """При наведении мыши"""
        self.draw_robot("happy")
    
    def on_leave(self, event):
        """Когда мышь уходит"""
        self.draw_robot("neutral")
    
    def setup_voice_assistant(self):
        """Настройка голосового помощника"""
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'russian' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
        self.engine.setProperty('rate', 180)
        
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
    
    def speak(self, text):
        """Озвучивание текста с анимацией"""
        def speak_with_animation():
            self.is_talking = True
            self.draw_robot("happy")
            self.engine.say(text)
            self.engine.runAndWait()
            self.is_talking = False
            self.draw_robot("neutral")
        
        thread = threading.Thread(target=speak_with_animation)
        thread.start()
    
    def get_joke(self):
        """Получение шутки"""
        jokes = [
            "Почему программисты путают Хэллоуин и Рождество? Потому что 31 Oct = 25 Dec",
            "Как программист ловит рыбу? Он делает переменную fish и ждет, пока она станет true",
            "Сколько программистов нужно, чтобы заменить лампочку? Ни одного, это аппаратная проблема",
            "Что говорит один бит другому? Прикрой меня, я шина!"
        ]
        return random.choice(jokes)
    
    def listen_command(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                print("Слушаю...")
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
                command = self.recognizer.recognize_google(audio, language="ru-RU")
                print(f"Распознано: {command}")
                return command.lower()
        except:
            return ""
    
    def process_command(self, command):
        """Обработка команд"""
        if "привет" in command:
            self.speak("Привет! Я Касо, твой робот-помощник!")
        elif "как дела" in command:
            self.speak("У меня всё отлично! А у тебя?")
        elif "шутка" in command:
            self.speak(self.get_joke())
        elif "время" in command:
            now = datetime.datetime.now().strftime("%H часов %M минут")
            self.speak(f"Сейчас {now}")
        elif "покажи" in command:
            self.speak("Я уже на экране!")
        elif "подойди" in command:
            self.move_to(500, 300, duration=1)
            self.speak("Я здесь!")
        elif "гуляй" in command:
            self.walk_random()
            self.speak("Начинаю прогулку по рабочему столу!")
        elif "стоп" in command:
            self.is_moving = False
            self.speak("Останавливаюсь")
        else:
            self.speak("Извините, я не понял команду")
    
    def voice_loop(self):
        """Цикл голосового управления"""
        self.speak("Касо активирован! Я на вашем рабочем столе!")
        
        while True:
            try:
                command = self.listen_command()
                if command and ("касо" in command or "робот" in command):
                    self.process_command(command)
                time.sleep(1)
            except:
                pass

# Запуск Касо
if __name__ == "__main__":
    print("🤖 Запуск Касо - Робот-андроид на рабочем столе...")
    print("💡 Возможности:")
    print("   • Перетаскивайте робота мышкой")
    print("   • Правая кнопка мыши - меню")
    print("   • Голосовые команды (скажите 'Касо' + команда)")
    print("   • Робот может бродить по экрану")
    
    robot = KasoRobot()