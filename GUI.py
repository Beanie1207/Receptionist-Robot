import re
import sys
import speech_recognition as sr
import threading
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QTextEdit
)
from PySide6.QtCore import QThread, Signal

from main import gpt_response, text_to_speech, speech_to_text, OUTPUT_FILE

class text_worker(QThread):
    finished = Signal(str)  

    def __init__(self, text):
        super().__init__()
        self.text_input = text

    def run(self):
        response = gpt_response(self.text_input)
        self.finished.emit(response)

class speech_worker(QThread):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()

    def run(self):
        try:
            text = speech_to_text()
            self.finished.emit(text)
        except sr.WaitTimeoutError:
            text = None
            self.finished.emit(text)

class MyWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("iVASTBot")
        self.setGeometry(0, 0, 800, 600)
        self.setStyleSheet("background-color: #fcfcfc; font-size: 20px;")

        main_layout = QVBoxLayout()
        
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: #e4eff9;
                border: 0px;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 18px;
            }
        """)

        main_layout.addWidget(self.chat_display)

        self.setLayout(main_layout)

        self.start()

    def start(self):
        self.append_message("Đang lắng nghe!", "bot")

        self.sp_worker = speech_worker()
        self.sp_worker.finished.connect(self.handle_speech)
        self.sp_worker.start()

    def handle_speech(self, text):
        if text:    
            self.append_message(f"{text}", "user")
            self.append_message("Đang suy nghĩ...", "bot")

            self.tx_worker = text_worker(text)
            self.tx_worker.finished.connect(self.handle_bot_response) 
            self.tx_worker.start()
        else:
            text_to_speech("Tôi có thể giúp gì cho bạn", OUTPUT_FILE)
            self.start()
        
    def handle_bot_response(self, response):
        if response is None:
            text_to_speech("Xin lỗi, bạn có thể hỏi lại được không", OUTPUT_FILE)
            self.start()
        else:
            bot_response = response  # Vì là str từ gpt_response
            bot_response = re.sub(r"\*", "", bot_response)
            # Không có motion vì main.py mới không có robot
            text_to_speech(bot_response, OUTPUT_FILE)
            
            # Cập nhật chat display: xóa "Đang suy nghĩ..." và thêm response thực
            # Để giống hệt, ta có thể append mới
            self.chat_display.undo()  # Xóa message "Đang suy nghĩ..." (nếu có thể, nhưng QTextEdit không undo dễ, nên append mới)
            self.append_message(bot_response, "bot")

            if self.tx_worker.isFinished(): 
                self.start() 

    def append_message(self, text, sender_type):
        if sender_type == "user":
            # User message bubble (right side, blue)
            bubble_html = f"""
            <table width="100%" style="margin: 8px 0;">
                <tr>
                    <td width="30%"></td>
                    <td width="70%" align="right">
                        <div style="
                            display: inline-block;
                            
                            color: #050505;
                            padding: 10px 15px;
                            border-radius: 18px;
                            word-wrap: break-word;
                            text-align: right;
                        ">
                            {text}
                        </div>
                    </td>
                </tr>
            </table>
            """
        else:
            # Bot message bubble (left side, gray)
            bubble_html = f"""
            <table width="100%" style="margin: 8px 0;">
                <tr>
                    <td width="70%" align="left" style="border: 1px;">
                        <div style="
                            display: inline-block;
                            
                            color: #050505;
                            padding: 10px 15px;
                            border-radius: 50px;
                            word-wrap: break-word;
                        ">
                            {text}
                        </div>
                    </td>
                    <td width="30%"></td>
                </tr>
            </table>
            """
        
        self.chat_display.insertHtml(bubble_html)
        # Auto scroll to bottom
        self.chat_display.verticalScrollBar().setValue(
            self.chat_display.verticalScrollBar().maximum()
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec())