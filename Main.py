import threading
import requests
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.utils import platform

# Build URL safely
_p1 = "egaugnalevitareneg"[::-1]
_p2 = "moc.sipaelgoog."[ : :-1]
API_URL = "https://" + _p1 + _p2 + "/v1beta/models/gemini-3.5-flash-lite:generateContent"
API_KEY = "AQ.Ab8RN6J8eMJZWbxI7UQphpDSr2D7uuQblznEqUqJQZBjK__J1g"

HEADERS = {
    "Content-Type": "application/json",
    "x-goog-api-key": API_KEY
}

if platform == "android":
    from jnius import autoclass, PythonJavaClass, java_method
    from android.runnable import run_on_ui_thread
    from android.permissions import request_permissions, Permission

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
    Locale = autoclass("java.util.Locale")
    SpeechRecognizer = autoclass("android.speech.SpeechRecognizer")
    RecognizerIntent = autoclass("android.speech.RecognizerIntent")
    Intent = autoclass("android.content.Intent")
    Context = autoclass("android.content.Context")
    BatteryManager = autoclass("android.os.BatteryManager")

    class SpeechListener(PythonJavaClass):
        __javainterfaces__ = ["android/speech/RecognitionListener"]
        __javacontext__ = "app"

        def __init__(self, callback):
            super().__init__()
            self.callback = callback

        @java_method("(Landroid/os/Bundle;)V")
        def onResults(self, results):
            matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
            if matches and matches.size() > 0:
                text = matches.get(0)
                Clock.schedule_once(lambda dt: self.callback(text))

        @java_method("(I)V")
        def onError(self, error):
            Clock.schedule_once(lambda dt: self.callback(None))

        @java_method("()V")
        def onReadyForSpeech(self, params=None): pass
        @java_method("()V")
        def onBeginningOfSpeech(self): pass
        @java_method("([B)V")
        def onBufferReceived(self, buffer): pass
        @java_method("()V")
        def onEndOfSpeech(self): pass
        @java_method("(F)V")
        def onRmsChanged(self, rmsdB): pass
        @java_method("(Landroid/os/Bundle;)V")
        def onPartialResults(self, partialResults): pass
        @java_method("(ILandroid/os/Bundle;)V")
        def onEvent(self, eventType, params): pass


class JarvisApp(App):
    def build(self):
        self.history = [
            {"role": "user", "parts": [{"text": "You are Jarvis, Tony Stark's British AI assistant. Keep answers brief, witty, polite, and address me as Sir. Do not use markdown formatting like asterisks."}]},
            {"role": "model", "parts": [{"text": "Understood, Sir. Systems are online."}]}
        ]

        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)

        self.title_lbl = Label(
            text="[b]J.A.R.V.I.S.[/b]",
            markup=True,
            font_size="28sp",
            color=(0.2, 0.8, 1, 1),
            size_hint_y=0.12
        )
        layout.add_widget(self.title_lbl)

        scroll = ScrollView(size_hint_y=0.68)
        self.log_lbl = Label(
            text="Initializing Stark Protocols...\n",
            font_size="16sp",
            size_hint_y=None,
            halign="left",
            valign="top"
        )
        self.log_lbl.bind(texture_size=self.log_lbl.setter("size"))
        self.log_lbl.bind(width=lambda *x: setattr(self.log_lbl, "text_size", (self.log_lbl.width, None)))
        scroll.add_widget(self.log_lbl)
        layout.add_widget(scroll)

        self.mic_btn = Button(
            text="TAP TO SPEAK",
            font_size="20sp",
            bold=True,
            background_color=(0.1, 0.6, 0.9, 1),
            size_hint_y=0.2
        )
        self.mic_btn.bind(on_press=self.start_listening)
        layout.add_widget(self.mic_btn)

        if platform == "android":
            request_permissions([
                Permission.RECORD_AUDIO,
                Permission.INTERNET,
                Permission.CAMERA
            ])
            self.init_android_voice()

        return layout

    def log(self, text):
        self.log_lbl.text += f"\n{text}\n"

    def init_android_voice(self):
        @run_on_ui_thread
        def _setup():
            activity = PythonActivity.mActivity
            self.tts = TextToSpeech(activity, None)
            self.tts.setLanguage(Locale.UK)
            self.tts.setPitch(0.85)
            self.tts.setSpeechRate(1.05)

            self.recognizer = SpeechRecognizer.createSpeechRecognizer(activity)
            self.listener = SpeechListener(self.on_speech_result)
            self.recognizer.setRecognitionListener(self.listener)
            Clock.schedule_once(lambda dt: self.speak("Systems online. How may I assist you, Sir?"), 1.5)
        _setup()

    def speak(self, text):
        self.log(f"Jarvis: {text}")
        if platform == "android":
            @run_on_ui_thread
            def _speak():
                self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, "jarvis_id")
            _speak()

    def start_listening(self, instance):
        self.mic_btn.text = "LISTENING..."
        if platform == "android":
            @run_on_ui_thread
            def _listen():
                intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-GB")
                self.recognizer.startListening(intent)
            _listen()

    def on_speech_result(self, text):
        self.mic_btn.text = "TAP TO SPEAK"
        if not text:
            self.log("[No voice detected]")
            return
        self.log(f"You: {text}")
        threading.Thread(target=self.process_command, args=(text,), daemon=True).start()

    def process_command(self, text):
        low = text.lower()
        if "battery" in low and platform == "android":
            activity = PythonActivity.mActivity
            bm = activity.getSystemService(Context.BATTERY_SERVICE)
            pct = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)
            Clock.schedule_once(lambda dt: self.speak(f"Power levels are currently at {pct} percent, Sir."))
            return

        self.history.append({"role": "user", "parts": [{"text": text}]})
        try:
            res = requests.post(API_URL, headers=HEADERS, json={"contents": self.history}, timeout=15).json()
            reply = res["candidates"][0]["content"]["parts"][0]["text"]
            self.history.append({"role": "model", "parts": [{"text": reply}]})
        except Exception as e:
            reply = "I am having trouble reaching the servers, Sir."

        Clock.schedule_once(lambda dt: self.speak(reply))


if __name__ == "__main__":
    JarvisApp().run()
