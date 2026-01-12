# app/ui.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import queue
from pathlib import Path
import os
from .worker import RenamerWorker
from .types import EventType, WorkerEvent

class MainWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Photo Camera Model Renamer")
        self.root.geometry("700x600")
        self.root.minimum_size = (600, 500)
        
        self.event_queue = queue.Queue()
        self.worker = None
        
        # UI 변수
        self.source_path_var = tk.StringVar(value="")
        self.progress_var = tk.DoubleVar(value=0.0)
        self.status_var = tk.StringVar(value="준비됨")
        self.count_var = tk.StringVar(value="0 / 0")
        
        self._setup_ui()
        
    def _setup_ui(self):
        """UI 위젯 배치"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. 소스 폴더 선택 영역
        folder_frame = ttk.LabelFrame(main_frame, text="소스 폴더 선택", padding="5")
        folder_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(folder_frame, textvariable=self.source_path_var, state='readonly').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(folder_frame, text="찾아보기...", command=self._browse_folder).pack(side=tk.RIGHT)

        # 2. 진행률 표시 영역
        progress_frame = ttk.LabelFrame(main_frame, text="진행 상태", padding="5")
        progress_frame.pack(fill=tk.X, pady=5)
        
        progress_info_frame = ttk.Frame(progress_frame)
        progress_info_frame.pack(fill=tk.X)
        
        ttk.Label(progress_info_frame, textvariable=self.status_var).pack(side=tk.LEFT)
        ttk.Label(progress_info_frame, textvariable=self.count_var).pack(side=tk.RIGHT)
        
        self.progressbar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progressbar.pack(fill=tk.X, pady=(5, 0))

        # 3. 로그 표시 영역
        log_frame = ttk.LabelFrame(main_frame, text="로그", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_area = scrolledtext.ScrolledText(log_frame, height=15, state='disabled', font=('Consolas', 9))
        self.log_area.pack(fill=tk.BOTH, expand=True)

        # 4. 컨트롤 버튼 (시작)
        self.start_button = ttk.Button(main_frame, text="변환 시작", command=self.start_processing)
        self.start_button.pack(pady=10)

    def _browse_folder(self):
        """폴더 선택 다이얼로그"""
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.source_path_var.set(os.path.normpath(folder_selected))

    def append_log(self, message: str):
        """로그 창에 메시지 추가"""
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def start_processing(self):
        """변환 작업 시작"""
        source_path = self.source_path_var.get()
        if not source_path:
            messagebox.showwarning("경고", "소스 폴더를 먼저 선택해주세요.")
            return
            
        if not Path(source_path).exists():
            messagebox.showerror("오류", "선택한 경로가 존재하지 않습니다.")
            return

        # UI 상태 업데이트
        self.start_button.config(state='disabled')
        self.status_var.set("처리 중...")
        self.append_log(f"--- 작업 시작: {source_path} ---")
        
        # 워커 스레드 생성 및 시작
        self.worker = RenamerWorker(Path(source_path), self.event_queue)
        self.worker.start()
        
        # 큐 폴링 시작
        self.root.after(100, self.process_queue)

    def process_queue(self):
        """워커로부터 이벤트를 수신하여 UI 업데이트"""
        try:
            while True:
                event = self.event_queue.get_nowait()
                if event.type == EventType.LOG:
                    self.append_log(event.message)
                elif event.type == EventType.PROGRESS:
                    curr, total = event.progress
                    self.progress_var.set((curr / total) * 100 if total > 0 else 0)
                    self.count_var.set(f"{curr} / {total}")
                elif event.type == EventType.DONE:
                    self.status_var.set("완료됨")
                    self.append_log("--- 작업 완료 ---")
                    if event.stats:
                        summary = (f"총 {event.stats.total_files}, 성공 {event.stats.success_count}, "
                                   f"불일치 {event.stats.pass_model_mismatch}, "
                                   f"토큰없음 {event.stats.pass_no_token}, 에러 {event.stats.error_count}")
                        self.append_log(f"요약: {summary}")
                    messagebox.showinfo("완료", "작업이 성공적으로 완료되었습니다.")
                elif event.type == EventType.ERROR_UI:
                    messagebox.showerror("오류", event.message)
                
        except queue.Empty:
            pass
        
        # 작업이 진행 중이면 계속 폴링
        if self.worker and self.worker.is_alive():
            self.root.after(100, self.process_queue)
        else:
            self.start_button.config(state='normal')

def create_app():
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()
