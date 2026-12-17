# -*- coding: utf-8 -*-
"""
Einfache Audio-Verwaltung: ein kurzer, prozedural erzeugter Klickton
fuer Schaltflaechen (Lautstaerke = Gesamt x Effekte) sowie die
Lautstaerke-Steuerung fuer Musik (Gesamt x Musik). Es ist noch kein
Musikstueck hinterlegt - der Regler ist bereits funktionsfaehig und
wirkt sofort, sobald spaeter ein Titel geladen wird
(pygame.mixer.music).

Kein Soundgeraet vorhanden (z. B. in einer Sandbox/CI-Umgebung)? Dann
laeuft das Spiel einfach lautlos weiter, ohne Fehler zu werfen.
"""
import array
import math

import pygame

SAMPLE_RATE = 22050


def _make_click_tone(freq=880, duration_ms=90, fade_ms=25):
    n_samples = int(SAMPLE_RATE * duration_ms / 1000)
    fade_samples = max(1, int(SAMPLE_RATE * fade_ms / 1000))
    buf = array.array('h')
    amplitude = 32767
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        fade = 1.0
        if i < fade_samples:
            fade = i / fade_samples
        elif i > n_samples - fade_samples:
            fade = (n_samples - i) / fade_samples
        sample = int(amplitude * 0.5 * fade * math.sin(2 * math.pi * freq * t))
        buf.append(sample)
        buf.append(sample)  # Stereo
    return buf.tobytes()


class SoundManager:
    def __init__(self, settings):
        self.settings = settings
        self.enabled = False
        self.click_sound = None
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2)
            self.click_sound = pygame.mixer.Sound(buffer=_make_click_tone())
            self.enabled = True
        except pygame.error:
            self.enabled = False  # z. B. kein Audiogeraet vorhanden

    def play_click(self):
        if self.enabled and self.click_sound:
            self.click_sound.set_volume(self.settings.effective_effects_volume())
            self.click_sound.play()

    def apply_music_volume(self):
        """Stellt die Lautstaerke fuer pygame.mixer.music ein. Wirkt sich
        aus, sobald ein Musikstueck geladen wird (aktuell ist noch
        keines hinterlegt)."""
        if self.enabled:
            try:
                pygame.mixer.music.set_volume(self.settings.effective_music_volume())
            except pygame.error:
                pass
