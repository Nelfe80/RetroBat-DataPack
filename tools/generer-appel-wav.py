"""Fabrique multiplayer/sounds/appel.wav par synthese : aucun son telecharge, aucune licence a porter.

Un trille de deux notes (880 Hz puis 660 Hz, enveloppe courte) repete quatre fois, puis un silence : 1,6 s environ, fait pour
tourner en boucle sur la sortie par defaut de Windows (System.Media.SoundPlayer.PlayLooping dans l'API). PCM 16 bits mono 22050 Hz :
l'API peut en baisser le niveau (alarme douce) sans autre decodeur. Le fichier est volontairement a niveau moyen : la sortie forte
le joue tel quel, la douce le ramene au tiers.

Usage : python tools/generer-appel-wav.py [sortie]   (par defaut multiplayer/sounds/appel.wav, relatif au depot)
Outil du labo : il sert une fois, le fichier produit est ce que les bornes recoivent. Domaine public (CC0), cree par nous.
"""
import math
import struct
import sys
import wave
from pathlib import Path

CADENCE = 22050
NOTES = [(880.0, 0.11), (660.0, 0.11)]
REPETITIONS = 4
SILENCE_FINAL_S = 0.55
NIVEAU = 0.55


def note(frequence, duree):
    n = int(CADENCE * duree)
    echantillons = []
    for i in range(n):
        t = i / CADENCE
        # attaque 8 ms, relache 25 ms : pas de claquement aux jonctions
        attaque = min(1.0, t / 0.008)
        relache = min(1.0, (duree - t) / 0.025)
        enveloppe = max(0.0, min(attaque, relache))
        # fondamentale + octave douce : un timbre de sonnerie, pas un bip pur
        valeur = math.sin(2 * math.pi * frequence * t) + 0.35 * math.sin(2 * math.pi * 2 * frequence * t)
        echantillons.append(valeur / 1.35 * enveloppe * NIVEAU)
    return echantillons


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "multiplayer" / "sounds" / "appel.wav"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    signal = []
    for _ in range(REPETITIONS):
        for frequence, duree in NOTES:
            signal += note(frequence, duree)
        signal += [0.0] * int(CADENCE * 0.05)
    signal += [0.0] * int(CADENCE * SILENCE_FINAL_S)
    with wave.open(str(sortie), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(CADENCE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767)) for v in signal))
    print(sortie, len(signal) / CADENCE, "s")


if __name__ == "__main__":
    main()
