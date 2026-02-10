import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pygame
from pygame import mixer
import threading
import time


class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Музыкальный плеер")
        self.root.geometry("800x560")
        self.root.resizable(False, False)

        # Инициализация pygame mixer
        pygame.init()
        mixer.init()

        # Переменные
        self.current_track = None
        self.playlist = []
        self.current_index = 0
        self.paused = False
        self.stopped = True
        self.volume_level = 0.7
        mixer.music.set_volume(self.volume_level)

        # Стили
        self.setup_styles()

        # Создание интерфейса
        self.create_widgets()

        # Запуск обновления прогресса
        self.update_progress()

        # Обработка закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_styles(self):
        """Настройка стилей элементов"""
        style = ttk.Style()
        style.configure("TButton", padding=5, font=('Arial', 10))
        style.configure("Title.TLabel", font=('Arial', 16, 'bold'))
        style.configure("Track.TLabel", font=('Arial', 11))

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Заголовок
        title_label = ttk.Label(
            self.root,
            text="🎵 Музыкальный Плеер",
            style="Title.TLabel"
        )
        title_label.pack(pady=10)

        # Фрейм для информации о треке
        info_frame = ttk.Frame(self.root)
        info_frame.pack(pady=5, padx=10, fill="x")

        self.track_label = ttk.Label(
            info_frame,
            text="Трек не выбран",
            style="Track.TLabel",
            anchor="center"
        )
        self.track_label.pack(fill="x")

        # Прогресс трека
        self.progress_frame = ttk.Frame(self.root)
        self.progress_frame.pack(pady=5, padx=10, fill="x")

        self.progress_label = ttk.Label(
            self.progress_frame,
            text="00:00 / 00:00"
        )
        self.progress_label.pack()

        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            length=400,
            mode='determinate'
        )
        self.progress_bar.pack(pady=5)

        # Фрейм для кнопок управления
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)

        # Кнопки управления
        buttons = [
            ("⏮", self.previous_track, 0, 0),
            ("⏯", self.play_pause, 0, 1),
            ("⏹", self.stop_track, 0, 2),
            ("⏭", self.next_track, 0, 3),
        ]

        for text, command, row, col in buttons:
            btn = ttk.Button(
                control_frame,
                text=text,
                command=command,
                width=5
            )
            btn.grid(row=row, column=col, padx=5)

        # Громкость
        volume_frame = ttk.Frame(self.root)
        volume_frame.pack(pady=10)

        ttk.Label(volume_frame, text="🔉").grid(row=0, column=0, padx=5)

        self.volume_scale = ttk.Scale(
            volume_frame,
            from_=0,
            to=100,
            value=self.volume_level * 100,
            command=self.change_volume,
            length=200
        )
        self.volume_scale.grid(row=0, column=1, padx=5)

        ttk.Label(volume_frame, text="🔊").grid(row=0, column=2, padx=5)

        self.volume_label = ttk.Label(
            volume_frame,
            text=f"{int(self.volume_level * 100)}%"
        )
        self.volume_label.grid(row=0, column=3, padx=5)

        # Фрейм для плейлиста
        playlist_frame = ttk.LabelFrame(self.root, text="Плейлист", padding=10)
        playlist_frame.pack(pady=10, padx=10, fill="both", expand=True)

        # Список плейлиста
        self.playlist_box = tk.Listbox(
            playlist_frame,
            height=10,
            selectmode=tk.SINGLE,
            font=('Arial', 10)
        )
        self.playlist_box.pack(side=tk.LEFT, fill="both", expand=True)

        # Скроллбар для плейлиста
        scrollbar = ttk.Scrollbar(
            playlist_frame,
            orient="vertical",
            command=self.playlist_box.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill="y")
        self.playlist_box.config(yscrollcommand=scrollbar.set)

        # Двойной клик для воспроизведения
        self.playlist_box.bind('<Double-Button-1>', self.play_selected)

        # Фрейм для кнопок плейлиста
        playlist_buttons_frame = ttk.Frame(self.root)
        playlist_buttons_frame.pack(pady=5)

        playlist_buttons = [
            ("Добавить трек", self.add_track),
            ("Удалить трек", self.remove_track),
            ("Очистить плейлист", self.clear_playlist),
        ]

        for text, command in playlist_buttons:
            btn = ttk.Button(
                playlist_buttons_frame,
                text=text,
                command=command
            )
            btn.pack(side=tk.LEFT, padx=5)

    def add_track(self):
        """Добавление трека в плейлист"""
        files = filedialog.askopenfilenames(
            title="Выберите аудиофайлы",
            filetypes=[
                ("Аудио файлы", "*.mp3 *.wav *.ogg *.flac"),
                ("Все файлы", "*.*")
            ]
        )

        if files:
            for file in files:
                if file not in self.playlist:
                    self.playlist.append(file)
                    track_name = os.path.basename(file)
                    self.playlist_box.insert(tk.END, track_name)

            if self.current_track is None and self.playlist:
                self.current_index = 0
                self.current_track = self.playlist[0]

    def remove_track(self):
        """Удаление выбранного трека из плейлиста"""
        selection = self.playlist_box.curselection()
        if selection:
            index = selection[0]
            self.playlist_box.delete(index)
            removed_track = self.playlist.pop(index)

            if removed_track == self.current_track:
                self.stop_track()
                self.current_track = None

            # Обновляем текущий индекс
            if self.playlist:
                self.current_index = min(self.current_index, len(self.playlist) - 1)
                if self.current_index >= 0:
                    self.current_track = self.playlist[self.current_index]

    def clear_playlist(self):
        """Очистка всего плейлиста"""
        if messagebox.askyesno("Очистка", "Очистить весь плейлист?"):
            self.stop_track()
            self.playlist.clear()
            self.playlist_box.delete(0, tk.END)
            self.current_track = None
            self.current_index = 0
            self.track_label.config(text="Трек не выбран")

    def play_selected(self, event=None):
        """Воспроизведение выбранного трека"""
        selection = self.playlist_box.curselection()
        if selection:
            self.stop_track()
            self.current_index = selection[0]
            self.play_track()

    def play_track(self):
        """Воспроизведение трека"""
        if self.playlist and self.current_index < len(self.playlist):
            try:
                self.current_track = self.playlist[self.current_index]
                track_name = os.path.basename(self.current_track)
                self.track_label.config(text=f"▶ {track_name}")

                mixer.music.load(self.current_track)
                mixer.music.play()
                self.paused = False
                self.stopped = False

                # Обновляем выделение в плейлисте
                self.playlist_box.selection_clear(0, tk.END)
                self.playlist_box.selection_set(self.current_index)
                self.playlist_box.see(self.current_index)

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось воспроизвести файл:\n{str(e)}")

    def play_pause(self):
        """Пауза/возобновление воспроизведения"""
        if self.current_track:
            if self.paused:
                mixer.music.unpause()
                self.paused = False
                track_name = os.path.basename(self.current_track)
                self.track_label.config(text=f"▶ {track_name}")
            elif mixer.music.get_busy() and not self.stopped:
                mixer.music.pause()
                self.paused = True
                track_name = os.path.basename(self.current_track)
                self.track_label.config(text=f"⏸ {track_name}")
            else:
                self.play_track()

    def stop_track(self):
        """Остановка воспроизведения"""
        if self.current_track:
            mixer.music.stop()
            self.stopped = True
            self.paused = False
            track_name = os.path.basename(self.current_track)
            self.track_label.config(text=f"⏹ {track_name}")

    def next_track(self):
        """Следующий трек"""
        if self.playlist:
            self.stop_track()
            self.current_index = (self.current_index + 1) % len(self.playlist)
            self.play_track()

    def previous_track(self):
        """Предыдущий трек"""
        if self.playlist:
            self.stop_track()
            self.current_index = (self.current_index - 1) % len(self.playlist)
            self.play_track()

    def change_volume(self, value):
        """Изменение громкости"""
        self.volume_level = float(value) / 100
        mixer.music.set_volume(self.volume_level)
        self.volume_label.config(text=f"{int(value)}%")

    def update_progress(self):
        """Обновление прогресса воспроизведения"""
        if mixer.music.get_busy() and not self.paused:
            try:
                # Получаем текущую позицию и длину трека
                current_pos = mixer.music.get_pos() / 1000  # в секундах

                # Загружаем длину трека (упрощенно)
                # В реальном приложении нужно использовать sound = pygame.mixer.Sound(file)
                # и sound.get_length() для получения точной длины
                length = 180  # Примерная длина в секундах (3 минуты)

                if current_pos < length:
                    progress = (current_pos / length) * 100
                    self.progress_bar['value'] = progress

                    # Форматируем время
                    current_time = self.format_time(current_pos)
                    total_time = self.format_time(length)
                    self.progress_label.config(text=f"{current_time} / {total_time}")
            except:
                pass

        # Повторно вызываем через 500 мс
        self.root.after(500, self.update_progress)

    def format_time(self, seconds):
        """Форматирование времени в MM:SS"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def on_closing(self):
        """Обработка закрытия приложения"""
        mixer.music.stop()
        mixer.quit()
        pygame.quit()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = MusicPlayer(root)
    root.mainloop()


if __name__ == "__main__":
    main()