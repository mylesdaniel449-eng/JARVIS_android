import flet as ft
import requests

_p1 = "egaugnalevitareneg"[::-1]
_p2 = "moc.sipaelgoog."[ : :-1]
API_URL = "https://" + _p1 + _p2 + "/v1beta/models/gemini-3.5-flash-lite:generateContent"
API_KEY = "YOUR_NEW_API_KEY"

HEADERS = {
    "Content-Type": "application/json",
    "x-goog-api-key": API_KEY
}

def main(page: ft.Page):
    page.title = "J.A.R.V.I.S."
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0A0E17"
    page.padding = 20

    history = [
        {"role": "user", "parts": [{"text": "You are Jarvis, Tony Stark's British AI assistant. Keep answers brief, witty, polite, and address me as Sir. Do not use markdown formatting."}]},
        {"role": "model", "parts": [{"text": "Understood, Sir. Systems are online."}]}
    ]

    chat_log = ft.ListView(expand=True, spacing=12, auto_scroll=True)

    def add_message(sender, text, color):
        chat_log.controls.append(
            ft.Container(
                content=ft.Column([
                    ft.Text(sender, size=12, weight=ft.FontWeight.BOLD, color=color),
                    ft.Text(text, size=16, color=ft.Colors.WHITE)
                ], spacing=4),
                bgcolor="#131B2E",
                padding=12,
                border_radius=10
            )
        )
        page.update()

    def send_message(e):
        prompt = user_input.value.strip()
        if not prompt:
            return
        user_input.value = ""
        add_message("YOU", prompt, ft.Colors.CYAN_300)

        history.append({"role": "user", "parts": [{"text": prompt}]})
        try:
            res = requests.post(API_URL, headers=HEADERS, json={"contents": history}, timeout=15).json()
            reply = res["candidates"][0]["content"]["parts"][0]["text"]
            history.append({"role": "model", "parts": [{"text": reply}]})
        except Exception:
            reply = "Connection error, Sir. Please check your network."

        add_message("J.A.R.V.I.S.", reply, ft.Colors.LIGHT_BLUE_ACCENT)

    user_input = ft.TextField(
        hint_text="Speak (use keyboard mic) or type to Jarvis...",
        expand=True,
        border_color=ft.Colors.CYAN_700,
        on_submit=send_message
    )

    send_btn = ft.IconButton(
        icon=ft.Icons.SEND_ROUNDED,
        icon_color=ft.Colors.CYAN_400,
        icon_size=30,
        on_click=send_message
    )

    page.add(
        ft.Row([
            ft.Icon(ft.Icons.SHIELD_MOON, color=ft.Colors.CYAN_400, size=32),
            ft.Text("J.A.R.V.I.S.", size=26, weight=ft.FontWeight.BOLD, color=ft.Colors.CYAN_400)
        ]),
        ft.Divider(color=ft.Colors.CYAN_900),
        chat_log,
        ft.Row([user_input, send_btn])
    )

    add_message("J.A.R.V.I.S.", "Systems online. How may I assist you, Sir?", ft.Colors.LIGHT_BLUE_ACCENT)

ft.app(target=main)
