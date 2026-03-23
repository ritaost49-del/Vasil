import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
from tkinter import scrolledtext


class TextEditorDB:
    def __init__(self, root):
        self.root = root
        self.root.title("Текстовый редактор - База данных")
        self.root.geometry("1000x700")

        self.current_note_id = None

        # Создание базы данных
        self.init_database()

        # Создание интерфейса
        self.create_menu()
        self.create_toolbar()
        self.create_main_layout()

        # Обновление времени
        self.update_time()

        # Загрузка списка записей
        self.load_notes_list()

        # Обработка закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def init_database(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect('text_editor.db')
        self.cursor = self.conn.cursor()

        # Создание таблицы для записей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                created_date TEXT NOT NULL,
                modified_date TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def create_menu(self):
        """Создание меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Создать запись", command=self.new_note, accelerator="Ctrl+N")
        file_menu.add_command(label="Сохранить", command=self.save_note, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.on_closing)

        # Меню "Правка"
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Правка", menu=edit_menu)
        edit_menu.add_command(label="Вырезать", command=self.cut_text, accelerator="Ctrl+X")
        edit_menu.add_command(label="Копировать", command=self.copy_text, accelerator="Ctrl+C")
        edit_menu.add_command(label="Вставить", command=self.paste_text, accelerator="Ctrl+V")

        # Меню "Записи"
        notes_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Записи", menu=notes_menu)
        notes_menu.add_command(label="Удалить запись", command=self.delete_note)
        notes_menu.add_command(label="Обновить список", command=self.load_notes_list)

        # Привязка горячих клавиш
        self.root.bind('<Control-n>', lambda e: self.new_note())
        self.root.bind('<Control-s>', lambda e: self.save_note())
        self.root.bind('<Control-x>', lambda e: self.cut_text())
        self.root.bind('<Control-c>', lambda e: self.copy_text())
        self.root.bind('<Control-v>', lambda e: self.paste_text())

    def create_toolbar(self):
        """Создание панели инструментов"""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        ttk.Button(toolbar, text="➕ Создать", command=self.new_note).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="💾 Сохранить", command=self.save_note).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🗑 Удалить", command=self.delete_note).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        ttk.Button(toolbar, text="✂ Вырезать", command=self.cut_text).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📋 Копировать", command=self.copy_text).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📎 Вставить", command=self.paste_text).pack(side=tk.LEFT, padx=2)

    def create_main_layout(self):
        """Создание основного макета"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

        # Левая панель - список записей
        left_frame = ttk.Frame(main_frame, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)

        ttk.Label(left_frame, text="📝 Список записей", font=("Arial", 12, "bold")).pack(pady=5)

        # Список записей
        self.notes_listbox = tk.Listbox(left_frame, font=("Arial", 10), height=25)
        self.notes_listbox.pack(expand=True, fill=tk.BOTH, pady=5)
        self.notes_listbox.bind('<<ListboxSelect>>', self.on_note_select)

        # Кнопка обновления списка
        ttk.Button(left_frame, text="🔄 Обновить список", command=self.load_notes_list).pack(pady=5)

        # Правая панель - редактор
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

        # Поле для заголовка
        title_frame = ttk.Frame(right_frame)
        title_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(title_frame, text="Заголовок:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.title_entry = ttk.Entry(title_frame, font=("Arial", 12))
        self.title_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Текстовое поле с прокруткой
        ttk.Label(right_frame, text="Содержание:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.text_area = scrolledtext.ScrolledText(
            right_frame,
            wrap=tk.WORD,
            font=("Arial", 11),
            height=20
        )
        self.text_area.pack(expand=True, fill=tk.BOTH, pady=5)

        # Статусная строка
        self.create_status_bar()

    def create_status_bar(self):
        """Создание статусной строки"""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_label = ttk.Label(status_frame, text="Готов к работе", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        self.time_label = ttk.Label(status_frame, text="", relief=tk.SUNKEN)
        self.time_label.pack(side=tk.RIGHT, padx=5)

        self.note_info_label = ttk.Label(status_frame, text="", relief=tk.SUNKEN)
        self.note_info_label.pack(side=tk.RIGHT, padx=5)

    def update_time(self):
        """Обновление даты и времени"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)

    def load_notes_list(self):
        """Загрузка списка записей из базы данных"""
        self.notes_listbox.delete(0, tk.END)

        self.cursor.execute('''
            SELECT id, title, modified_date 
            FROM notes 
            ORDER BY modified_date DESC
        ''')

        notes = self.cursor.fetchall()
        for note in notes:
            note_id, title, modified_date = note
            # Форматируем дату для отображения
            date_obj = datetime.strptime(modified_date, "%Y-%m-%d %H:%M:%S")
            formatted_date = date_obj.strftime("%d.%m.%Y %H:%M")
            display_text = f"{title} [{formatted_date}]"
            self.notes_listbox.insert(tk.END, display_text)
            # Сохраняем ID записи как атрибут элемента списка
            self.notes_listbox.itemconfig(tk.END, {'id': note_id})

        self.status_label.config(text=f"Загружено записей: {len(notes)}")

    def on_note_select(self, event):
        """Обработка выбора записи из списка"""
        selection = self.notes_listbox.curselection()
        if selection:
            index = selection[0]
            # Получаем ID записи из элемента списка
            note_id = self.get_note_id_from_listbox(index)
            if note_id:
                self.load_note(note_id)

    def get_note_id_from_listbox(self, index):
        """Получение ID записи из Listbox"""
        # Простой способ - хранить ID в отдельном списке
        # Загружаем все ID при загрузке списка
        if not hasattr(self, 'note_ids'):
            self.note_ids = []

        # Если список ID пуст, загружаем его
        if not self.note_ids or len(self.note_ids) <= index:
            self.cursor.execute('SELECT id FROM notes ORDER BY modified_date DESC')
            self.note_ids = [row[0] for row in self.cursor.fetchall()]

        if index < len(self.note_ids):
            return self.note_ids[index]
        return None

    def load_note(self, note_id):
        """Загрузка записи из базы данных"""
        self.cursor.execute('SELECT id, title, content, created_date, modified_date FROM notes WHERE id = ?',
                            (note_id,))
        note = self.cursor.fetchone()

        if note:
            self.current_note_id = note[0]
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, note[1])

            self.text_area.delete(1.0, tk.END)
            if note[2]:
                self.text_area.insert(1.0, note[2])

            # Обновляем информацию в статусной строке
            created = datetime.strptime(note[3], "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y %H:%M")
            modified = datetime.strptime(note[4], "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y %H:%M")
            self.note_info_label.config(text=f"Создано: {created} | Изменено: {modified}")
            self.status_label.config(text=f"Загружена запись: {note[1]}")

    def new_note(self):
        """Создание новой записи"""
        # Спрашиваем, нужно ли сохранить текущую запись
        if self.current_note_id and (self.title_entry.get() or self.text_area.get(1.0, tk.END).strip()):
            answer = messagebox.askyesnocancel("Сохранение", "Сохранить текущую запись?")
            if answer is True:
                self.save_note()
            elif answer is None:
                return

        # Очищаем поля
        self.title_entry.delete(0, tk.END)
        self.text_area.delete(1.0, tk.END)
        self.current_note_id = None
        self.note_info_label.config(text="")
        self.status_label.config(text="Создание новой записи")
        self.title_entry.focus()

    def save_note(self):
        """Сохранение записи в базу данных"""
        title = self.title_entry.get().strip()
        content = self.text_area.get(1.0, tk.END).strip()

        if not title:
            messagebox.showwarning("Предупреждение", "Введите заголовок записи!")
            self.title_entry.focus()
            return

        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.current_note_id:
            # Обновление существующей записи
            self.cursor.execute('''
                UPDATE notes 
                SET title = ?, content = ?, modified_date = ?
                WHERE id = ?
            ''', (title, content, current_time, self.current_note_id))
            self.status_label.config(text=f"Запись обновлена: {title}")
            messagebox.showinfo("Успех", "Запись успешно обновлена!")
        else:
            # Создание новой записи
            self.cursor.execute('''
                INSERT INTO notes (title, content, created_date, modified_date)
                VALUES (?, ?, ?, ?)
            ''', (title, content, current_time, current_time))
            self.current_note_id = self.cursor.lastrowid
            self.status_label.config(text=f"Создана новая запись: {title}")
            messagebox.showinfo("Успех", "Запись успешно сохранена!")

        self.conn.commit()

        # Обновляем информацию о дате
        self.note_info_label.config(text=f"Создано: {current_time} | Изменено: {current_time}")

        # Обновляем список записей
        self.load_notes_list()

        # Выделяем текущую запись в списке
        self.highlight_current_note()

    def highlight_current_note(self):
        """Выделение текущей записи в списке"""
        if self.current_note_id:
            # Обновляем список ID
            self.cursor.execute('SELECT id FROM notes ORDER BY modified_date DESC')
            self.note_ids = [row[0] for row in self.cursor.fetchall()]

            if self.current_note_id in self.note_ids:
                index = self.note_ids.index(self.current_note_id)
                self.notes_listbox.selection_clear(0, tk.END)
                self.notes_listbox.selection_set(index)
                self.notes_listbox.see(index)

    def delete_note(self):
        """Удаление записи из базы данных"""
        if not self.current_note_id:
            messagebox.showwarning("Предупреждение", "Нет выбранной записи для удаления!")
            return

        # Получаем заголовок записи для сообщения
        title = self.title_entry.get()
        answer = messagebox.askyesno("Подтверждение", f"Удалить запись '{title}'?")

        if answer:
            self.cursor.execute('DELETE FROM notes WHERE id = ?', (self.current_note_id,))
            self.conn.commit()

            # Очищаем поля
            self.title_entry.delete(0, tk.END)
            self.text_area.delete(1.0, tk.END)
            self.current_note_id = None
            self.note_info_label.config(text="")

            # Обновляем список записей
            self.load_notes_list()

            self.status_label.config(text=f"Запись '{title}' удалена")
            messagebox.showinfo("Успех", "Запись успешно удалена!")

    def cut_text(self):
        """Вырезать текст"""
        self.text_area.event_generate("<<Cut>>")

    def copy_text(self):
        """Копировать текст"""
        self.text_area.event_generate("<<Copy>>")

    def paste_text(self):
        """Вставить текст"""
        self.text_area.event_generate("<<Paste>>")

    def on_closing(self):
        """Обработка закрытия окна"""
        if self.current_note_id and (self.title_entry.get() or self.text_area.get(1.0, tk.END).strip()):
            answer = messagebox.askyesnocancel("Сохранение", "Сохранить изменения перед выходом?")
            if answer is True:
                self.save_note()
                self.conn.close()
                self.root.destroy()
            elif answer is False:
                self.conn.close()
                self.root.destroy()
        else:
            self.conn.close()
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = TextEditorDB(root)
    root.mainloop()