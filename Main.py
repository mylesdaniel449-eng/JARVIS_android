import json
import time
import threading
import urllib.request
import flet as ft

_p1 = "egaugnalevitareneg"[::-1]
_p2 = "moc.sipaelgoog."[::-1]
API_URL = "https://" + _p1 + _p2 + "/v1beta/models/gemini-3.5-flash-lite:generateContent"
API_KEY = "YOUR_NEW_API_KEY"

def post_json(url, payload, headers=None, timeout=20):
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main(page: ft.Page):
    page.title = "J.A.R.V.I.S."
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#030812"
    page.padding = 0

    is_active = {"state": False}
    history = [
        {"role": "user", "parts": [{"text": "You are Jarvis, Tony Stark's British AI assistant. Keep answers brief, witty, polite, and address me as Sir. Do not use markdown formatting."}]},
        {"role": "model", "parts": [{"text": "Understood, Sir. Standalone systems are online."}]}
    ]

    status_text = ft.Text(
        "J.A.R.V.I.S. // STANDALONE MODE",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.CYAN_300,
        text_align=ft.TextAlign.CENTER
    )

    subtitle_text = ft.Text(
        "Systems online. Tap the core to speak, Sir.",
        size=15,
        color=ft.Colors.WHITE,
        text_align=ft.TextAlign.CENTER,
        max_lines=4,
        overflow=ft.TextOverflow.ELLIPSIS
    )

    outer_hud_ring = ft.Container(
        width=260,
        height=260,
        border_radius=130,
        border=ft.border.all(2, ft.Colors.with_opacity(0.35, ft.Colors.CYAN_400)),
        bgcolor=ft.Colors.with_opacity(0.04, ft.Colors.CYAN_400),
    )

    middle_pulse_ring = ft.Container(
        width=185,
        height=185,
        border_radius=93,
        border=ft.border.all(4, ft.Colors.CYAN_400),
        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.CYAN_500),
        scale=1.0,
        animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_IN_OUT),
    )

    inner_core = ft.Container(
        width=115,
        height=115,
        border_radius=58,
        bgcolor=ft.Colors.with_opacity(0.4, ft.Colors.CYAN_700),
        border=ft.border.all(3, ft.Colors.LIGHT_BLUE_ACCENT),
        alignment=ft.alignment.center,
        content=ft.Icon(ft.Icons.MIC, color=ft.Colors.WHITE, size=48),
        shadow=ft.BoxShadow(spread_radius=6, blur_radius=30, color=ft.Colors.CYAN_400),
        scale=1.0,
        animate_scale=ft.Animation(250, ft.AnimationCurve.EASE_IN_OUT),
    )

    def pulse_loop():
        grow = True
        while True:
            if is_active["state"]:
                middle_pulse_ring.scale = 1.25 if grow else 0.92
                inner_core.scale = 1.14 if grow else 0.95
                middle_pulse_ring.border = ft.border.all(5, ft.Colors.LIGHT_BLUE_ACCENT if grow else ft.Colors.CYAN_400)
                grow = not grow
                page.update()
                time.sleep(0.3)
            else:
                if middle_pulse_ring.scale != 1.0:
                    middle_pulse_ring.scale = 1.0
                    inner_core.scale = 1.0
                    page.update()
                time.sleep(0.2)

    threading.Thread(target=pulse_loop, daemon=True).start()

    def process_prompt(prompt):
        if not prompt:
            return
        is_active["state"] = True
        status_text.value = "PROCESSING // STARK SERVER"
        subtitle_text.value = f"You: {prompt}"
        page.update()

        history.append({"role": "user", "parts": [{"text": prompt}]})
        try:
            res = post_json(API_URL, {"contents": history}, headers={"x-goog-api-key": API_KEY}, timeout=15)
            reply = res["candidates"][0]["content"]["parts"][0]["text"]
            history.append({"role": "model", "parts": [{"text": reply}]})
        except Exception:
            history.pop()
            reply = "Connection error, Sir. Please check your internet or API key."

        status_text.value = "J.A.R.V.I.S. // RESPONDING"
        subtitle_text.value = reply
        page.update()

        time.sleep(max(2.0, len(reply) * 0.05))
        is_active["state"] = False
        status_text.value = "J.A.R.V.I.S. // STANDBY"
        page.update()

    def on_mic_tap(e):
        is_active["state"] = not is_active["state"]
        if is_active["state"]:
            status_text.value = "LISTENING // SPEAK NOW"
            subtitle_text.value = "Tap the keyboard mic below to speak, Sir..."
            user_input.focus()
        else:
            status_text.value = "J.A.R.V.I.S. // STANDBY"
        page.update()

    mic_stack = ft.GestureDetector(
        on_tap=on_mic_tap,
        content=ft.Stack(
            [outer_hud_ring, middle_pulse_ring, inner_core],
            width=270,
            height=270,
            alignment=ft.alignment.center,
        )
    )

    def on_submit(e):
        text = user_input.value.strip()
        user_input.value = ""
        page.update()
        threading.Thread(target=process_prompt, args=(text,), daemon=True).start()

    user_input = ft.TextField(
        hint_text="Speak (keyboard mic) or type command...",
        expand=True,
        border_color=ft.Colors.CYAN_700,
        bgcolor="#091326",
        color=ft.Colors.WHITE,
        on_submit=on_submit
    )

    send_btn = ft.IconButton(
        icon=ft.Icons.SEND_ROUNDED,
        icon_color=ft.Colors.CYAN_400,
        on_click=on_submit
    )

    page.add(
        ft.Container(
            expand=True,
            gradient=ft.RadialGradient(
                center=ft.alignment.center,
                radius=1.2,
                colors=["#0A223D", "#030812"],
            ),
            padding=ft.padding.only(top=50, bottom=25, left=20, right=20),
            content=ft.Column(
                [
                    status_text,
                    ft.Container(expand=True),
                    mic_stack,
                    ft.Container(height=15),
                    ft.Container(
                        content=subtitle_text,
                        bgcolor="#081428",
                        padding=15,
                        border_radius=12,
                        border=ft.border.all(1, ft.Colors.CYAN_800),
                    ),
                    ft.Container(expand=True),
                    ft.Row([user_input, send_btn])
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )
    )

ft.app(target=main)






