import hashlib
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinterdnd2 import TkinterDnD, DND_FILES

from encrypt import encrypt_file
from decrypt import decrypt_file


class EncryptDecryptGUI(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()

        self.title("파일 암호화/복호화 프로그램") # 창 이름
        self.geometry("500x500") # 창 크기

        self.mode = tk.StringVar(value="encrypt") # 모드 변수 지정 및 초기화("encrypt")
        self.selected_files = [] # 선택된 파일 리스트

        self.build_ui()


    def build_ui(self):
        # 모드 선택 프레임
        mode_frame = tk.Frame(self)
        mode_frame.pack(pady=5) # 상하 여백 5px

        tk.Radiobutton(mode_frame, text="암호화", variable=self.mode, value="encrypt").grid(row=0, column=0, padx=10)
        tk.Radiobutton(mode_frame, text="복호화", variable=self.mode, value="decrypt").grid(row=0, column=1, padx=10)


        # 비밀키 입력 프레임
        key_frame = tk.Frame(self)
        key_frame.pack(pady=5)

        tk.Label(key_frame, text="비밀키: ").pack(side="left")
        self.entry_key = tk.Entry(key_frame, show="*", width=40)
        self.entry_key.pack(side="left")

        self.show_key = tk.BooleanVar(value=False)
        tk.Checkbutton(key_frame, text="표시", variable=self.show_key, command=self.toggle_show_key).pack(side="left")


        # 안내 문구
        label = tk.Label(self, text="파일을 드래그하거나 아래 버튼으로 추가하세요.")
        label.pack(pady=5)


        # 리스트 박스 프레임
        frame_list = tk.Frame(self)
        frame_list.pack(fill="both", expand=True, padx=10, pady=5)

        self.listbox = tk.Listbox(frame_list, selectmode="extended")
        self.listbox.pack(fill="both", expand=True)

        self.listbox.drop_target_register(DND_FILES)
        self.listbox.dnd_bind("<<Drop>>", self.on_drop)


        # 버튼들
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="파일 추가", command=self.add_files).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="목록 비우기", command=self.clear_list).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="실행", command=self.run).grid(row=0, column=2, padx=5)


    def toggle_show_key(self): # 비밀번호 숨기기
        self.entry_key.config(show="" if self.show_key.get() else "*") # self.show_key가 체크되어있으면 보이기


    # 파일 관리
    def add_files(self): # 파일 추가
        paths = filedialog.askopenfilenames()
        for p in paths:
            if p not in self.selected_files:
                self.selected_files.append(p)
                self.listbox.insert(tk.END, p)


    def clear_list(self): # 선택된 파일 목록 비우기
        self.selected_files.clear()
        self.listbox.delete(0, tk.END)


    def on_drop(self, event): # 드래그 드롭으로 파일 선택
        for p in self.tk.splitlist(event.data):
            if p not in self.selected_files:
                self.selected_files.append(p)
                self.listbox.insert(tk.END, p)


    # 실행
    def run(self):
        if not self.selected_files:
            messagebox.showerror("오류", "파일을 추가하세요.")
            return

        password = self.entry_key.get()
        if not password:
            messagebox.showerror("오류", "비밀키를 입력하세요.")
            return

        # 비밀번호 → SHA-256의 16바이트 키 
        key = hashlib.sha256(password.encode()).digest()

        mode = self.mode.get()
        results = []

        for path in self.selected_files:
            try:
                if mode == "encrypt":
                    enc_path = encrypt_file(path, key)
                    results.append(f"[암호화 성공] {path} → {enc_path}")

                else:
                    dec_path, original_name = decrypt_file(path, key)
                    results.append(f"[복호화 성공] {path} → {dec_path}")

            except Exception as e:
                results.append(f"[오류] {path}: {e}")

        messagebox.showinfo("결과", "\n".join(results))















