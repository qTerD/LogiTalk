import base64
import io
import threading
from socket import socket, AF_INET, SOCK_STREAM
from datetime import datetime

from customtkinter import *
from tkinter import filedialog, colorchooser
from PIL import Image
import os

set_appearance_mode("dark")
set_default_color_theme("blue")

class RegisterWindow(CTk):
    def __init__(self):
        super().__init__()
        self.username = None
        self.avatar_color = "#3b8ed0" # Колір за замовчуванням
        self.title('Приєднатися до LogiTalk')
        self.geometry('350x450')

        CTkLabel(self, text='Вхід в LogiTalk', font=('Arial', 24, 'bold')).pack(pady=20)
        
        self.name_entry = CTkEntry(self, placeholder_text='Ваше імʼя', width=200)
        self.name_entry.pack(pady=10)

        self.host_entry = CTkEntry(self, placeholder_text='Хост (localhost)', width=200)
        self.host_entry.insert(0, "localhost")
        self.host_entry.pack(pady=5)
        
        self.port_entry = CTkEntry(self, placeholder_text='Порт (12334)', width=200)
        self.port_entry.insert(0, "12334")
        self.port_entry.pack(pady=5)

        CTkLabel(self, text='Оберіть колір аватарки:').pack(pady=(10, 0))
        self.color_preview = CTkFrame(self, width=40, height=40, fg_color=self.avatar_color, corner_radius=20)
        self.color_preview.pack(pady=5)
        
        self.btn_color = CTkButton(self, text="Обрати колір", command=self.choose_color)
        self.btn_color.pack(pady=5)

        self.submit_button = CTkButton(self, text='Приєднатися', command=self.start_chat, fg_color="#2fa572")
        self.submit_button.pack(pady=20)

    def choose_color(self):
        color = colorchooser.askcolor(title="Оберіть колір аватарки")[1]
        if color:
            self.avatar_color = color
            self.color_preview.configure(fg_color=color)

    def start_chat(self):
        self.username = self.name_entry.get().strip()
        if not self.username: return
        
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect((self.host_entry.get(), int(self.port_entry.get())))
            # Надсилаємо specs: Ім'я та Колір аватарки
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!|{self.avatar_color}\n"
            self.sock.send(hello.encode('utf-8'))

            self.withdraw()
            win = MainWindow(self.sock, self.username, self.avatar_color)
            win.mainloop()
        except Exception as e:
            print(f"Помилка підключення: {e}")

class MainWindow(CTk):
    def __init__(self, sock, username, avatar_color):
        super().__init__()
        self.sock = sock
        self.username = username
        self.avatar_color = avatar_color

        self.geometry('600x500')
        self.title("LogiTalk Chat")

        # Меню (ліва панель)
        self.menu_frame = CTkFrame(self, width=0, height=500)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        
        self.is_show_menu = False
        self.btn_menu = CTkButton(self, text='☰', command=self.toggle_show_menu, width=40)
        self.btn_menu.place(x=10, y=10)

        # Поле чату
        self.chat_field = CTkScrollableFrame(self)
        
        # Керування повідомленнями
        self.input_frame = CTkFrame(self, fg_color="transparent")
        self.message_entry = CTkEntry(self.input_frame, placeholder_text='Повідомлення...')
        self.message_entry.bind("<Return>", lambda event: self.send_message())
        self.send_button = CTkButton(self.input_frame, text='➤', width=50, command=self.send_message)
        self.emoji_button = CTkButton(self.input_frame, text='😊', width=40, command=self.open_emoji_picker)
        self.img_button = CTkButton(self.input_frame, text='🖼', width=40, command=self.open_image)

        self.adaptive_ui()
        threading.Thread(target=self.recv_message, daemon=True).start()

    def adaptive_ui(self):
        h = self.winfo_height()
        w = self.winfo_width()
        menu_w = self.menu_frame.winfo_width()

        self.menu_frame.configure(height=h)
        self.chat_field.place(x=menu_w + 10, y=50)
        self.chat_field.configure(width=w - menu_w - 40, height=h - 120)

        self.input_frame.place(x=menu_w + 10, y=h - 60)
        self.input_frame.configure(width=w - menu_w - 20)
        
        self.message_entry.configure(width=w - menu_w - 200)
        self.message_entry.grid(row=0, column=0, padx=5)
        self.emoji_button.grid(row=0, column=1, padx=2)
        self.img_button.grid(row=0, column=2, padx=2)
        self.send_button.grid(row=0, column=3, padx=5)

        self.after(50, self.adaptive_ui)

    def toggle_show_menu(self):
        if not self.is_show_menu:
            self.is_show_menu = True
            self.animate_open()
        else:
            self.is_show_menu = False
            self.animate_close()

    def animate_open(self):
        cur_w = self.menu_frame.winfo_width()
        if cur_w < 180:
            self.menu_frame.configure(width=cur_w + 20)
            self.after(10, self.animate_open)
        else:
            self.draw_menu_content()

    def animate_close(self):
        cur_w = self.menu_frame.winfo_width()
        if cur_w > 0:
            for widget in self.menu_frame.winfo_children(): widget.destroy()
            self.menu_frame.configure(width=cur_w - 20)
            self.after(10, self.animate_close)

    def draw_menu_content(self):
        CTkLabel(self.menu_frame, text="Налаштування", font=("Arial", 16, "bold")).pack(pady=20)
        
        CTkLabel(self.menu_frame, text="Колір фону:").pack()
        CTkButton(self.menu_frame, text="Чорний", fg_color="black", command=lambda: self.change_bg("black")).pack(pady=2)
        CTkButton(self.menu_frame, text="Білий", fg_color="white", text_color="black", command=lambda: self.change_bg("white")).pack(pady=2)
        CTkButton(self.menu_frame, text="Сірий", fg_color="gray", command=lambda: self.change_bg("#2b2b2b")).pack(pady=2)

    def change_bg(self, color):
        self.chat_field.configure(fg_color=color)

    def open_emoji_picker(self):
        emojis = ["😊", "😂", "❤️", "👍", "😎", "🔥", "😭", "😮", "🙏", "✨"]
        picker = CTkToplevel(self)
        picker.title("Emoji")
        picker.geometry("200x150")
        frame = CTkFrame(picker)
        frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        r, c = 0, 0
        for e in emojis:
            btn = CTkButton(frame, text=e, width=30, command=lambda x=e: self.message_entry.insert(END, x))
            btn.grid(row=r, column=c, padx=2, pady=2)
            c += 1
            if c > 4: 
                c = 0
                r += 1

    def add_message(self, author, message, color="#3b8ed0", img=None):
        time_str = datetime.now().strftime("%H:%M")
        msg_wrapper = CTkFrame(self.chat_field, fg_color="transparent")
        msg_wrapper.pack(fill="x", pady=5, padx=5)

        # Контейнер для аватарки та контенту
        content_frame = CTkFrame(msg_wrapper, fg_color="#333333" if author != self.username else "#1e5d8a")
        content_frame.pack(side="left", anchor="nw")

        # Аватарка (кольорове коло/квадрат)
        ava = CTkFrame(content_frame, width=30, height=30, fg_color=color, corner_radius=15)
        ava.pack(side="left", padx=5, pady=5)

        # Текст повідомлення
        text_container = CTkFrame(content_frame, fg_color="transparent")
        text_container.pack(side="left", padx=5, pady=5)
        
        header_text = f"{author}  [{time_str}]"
        CTkLabel(text_container, text=header_text, font=("Arial", 10, "italic"), text_color="lightgray").pack(anchor="w")
        
        if img:
            CTkLabel(text_container, text="", image=img).pack(pady=2)
        
        CTkLabel(text_container, text=message, wraplength=300, justify="left").pack(anchor="w")

        # Авто прокрутка вниз
        self.chat_field._parent_canvas.yview_moveto(1.0)

    def send_message(self):
        text = self.message_entry.get().strip()
        if text:
            # Формат: ТИП@АВТОР@ПОВІДОМЛЕННЯ|КОЛІР_АВИ
            data = f"TEXT@{self.username}@{text}|{self.avatar_color}\n"
            try:
                self.sock.sendall(data.encode())
                self.add_message(self.username, text, self.avatar_color)
            except: pass
            self.message_entry.delete(0, END)

    def open_image(self):
        path = filedialog.askopenfilename()
        if not path: return
        try:
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            data = f"IMAGE@{self.username}@{os.path.basename(path)}@{b64}|{self.avatar_color}\n"
            self.sock.sendall(data.encode())
            
            p_img = Image.open(path)
            ctk_img = CTkImage(p_img, size=(200, 200))
            self.add_message(self.username, "", self.avatar_color, img=ctk_img)
        except Exception as e:
            print(e)

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(1024*10)
                if not chunk: break
                buffer += chunk.decode('utf-8', errors='ignore')
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except: break

    def handle_line(self, line):
        if not line: return
        try:
            # Парсимо повідомлення та колір (розділені '|')
            main_part, color = line.rsplit("|", 1) if "|" in line else (line, "#3b8ed0")
            parts = main_part.split("@", 3)
            m_type, author = parts[0], parts[1]

            if author == self.username: return # Вже відображено локально

            if m_type == "TEXT":
                self.add_message(author, parts[2], color)
            elif m_type == "IMAGE":
                img_data = base64.b64decode(parts[3])
                p_img = Image.open(io.BytesIO(img_data))
                ctk_img = CTkImage(p_img, size=(200, 200))
                self.add_message(author, f"Фото: {parts[2]}", color, img=ctk_img)
        except: pass

if __name__ == "__main__":
    RegisterWindow().mainloop()
