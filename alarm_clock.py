import tkinter as tk
from tkinter import messagebox
import datetime
import threading
import time
import platform
import os

# ---- MP3 playback (requires pip install playsound) ----
try:
    from playsound import playsound
    _HAS_PLAYSOUND = True
except ImportError:
    _HAS_PLAYSOUND = False

ALARM_MP3 = "alarm.mp3"


def play_alarm_sound():
    """Play MP3 or fallback beeps once (looping handled outside)."""
    if _HAS_PLAYSOUND and os.path.exists(ALARM_MP3):
        try:
            playsound(ALARM_MP3)
            return
        except Exception:
            pass

    # fallback beep
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(2000, 400)
        else:
            print("\a")
    except Exception:
        print("\a")


class AlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Alarm Clock")
        self.root.geometry("320x230")

        self.is_running = False
        self.alarm_active = False        # <-- NEW FLAG
        self.snooze_minutes = 5

        tk.Label(root, text="Set Alarm Time (HH:MM)").pack(pady=(15, 5))
        self.time_entry = tk.Entry(root, font=("Arial", 14), justify="center")
        self.time_entry.insert(0, "07:00")
        self.time_entry.pack(pady=5)

        self.status_label = tk.Label(root, text="Alarm not set", fg="gray")
        self.status_label.pack(pady=10)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="Start Alarm", width=12,
                  command=self.start_alarm).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Stop Alarm", width=12,
                  command=self.stop_alarm).grid(row=0, column=1, padx=5)

        sound_msg = "MP3 enabled" if (_HAS_PLAYSOUND and os.path.exists(ALARM_MP3)) else "Using fallback beep"
        self.sound_label = tk.Label(root, text=sound_msg, fg="blue", font=("Arial", 8))
        self.sound_label.pack(pady=(5, 0))

    def start_alarm(self):
        alarm_time = self.time_entry.get().strip()

        if not self._validate_time(alarm_time):
            messagebox.showerror("Invalid Time", "Please enter time in HH:MM format.")
            return

        self.is_running = False
        self.alarm_active = False
        time.sleep(0.05)

        self.is_running = True
        self.status_label.config(text=f"Alarm set for {alarm_time}", fg="green")

        threading.Thread(
            target=self._alarm_loop, args=(alarm_time,), daemon=True
        ).start()

    def stop_alarm(self):
        self.is_running = False
        self.alarm_active = False   # <--- stops sound loop
        self.status_label.config(text="Alarm stopped", fg="red")

    def _alarm_loop(self, alarm_time):
        while self.is_running:
            now = datetime.datetime.now().strftime("%H:%M")
            if now == alarm_time:
                self.is_running = False
                self.root.after(0, self._trigger_alarm)
                break
            time.sleep(1)

    def _trigger_alarm(self):
        self.alarm_active = True  # enable loop
        threading.Thread(target=self._alarm_sound_loop, daemon=True).start()
        self._show_alarm_dialog()

    def _alarm_sound_loop(self):
        """Loop sound continuously until stopped."""
        while self.alarm_active:
            play_alarm_sound()
            time.sleep(0.1)

    def _show_alarm_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Alarm")
        dialog.geometry("260x130")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="⏰ Alarm time reached!", font=("Arial", 12, "bold")).pack(pady=(15, 5))
        tk.Label(dialog, text=f"Snooze for {self.snooze_minutes} minutes\nor dismiss the alarm.",
                 font=("Arial", 10)).pack(pady=5)

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text=f"Snooze {self.snooze_minutes} min",
                  width=14, command=lambda: self._snooze(dialog)).grid(row=0, column=0, padx=5)

        tk.Button(btn_frame, text="Dismiss",
                  width=10, command=lambda: self._dismiss(dialog)).grid(row=0, column=1, padx=5)

    def _snooze(self, dialog):
        dialog.destroy()
        self.alarm_active = False  # stop the sound loop

        new_time = (datetime.datetime.now() +
                    datetime.timedelta(minutes=self.snooze_minutes)).strftime("%H:%M")

        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, new_time)
        self.status_label.config(text=f"Snoozed to {new_time}", fg="orange")

        self.start_alarm()

    def _dismiss(self, dialog):
        dialog.destroy()
        self.alarm_active = False
        self.status_label.config(text="Alarm dismissed", fg="gray")

    def _validate_time(self, text):
        try:
            datetime.datetime.strptime(text, "%H:%M")
            return True
        except ValueError:
            return False


if __name__ == "__main__":
    root = tk.Tk()
    AlarmApp(root)
    root.mainloop()
