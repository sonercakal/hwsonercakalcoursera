"""
"Minik Ellerim" - ozgun Turkce bebek/cocuk sarkisi
Soz ve muzik: bu proje icin ozgun olarak uretilmistir (mevcut hicbir sarkidan alinti yoktur).

Her satir: id, metin (TTS + altyazi icin), sahne/aksiyon etiketi, satir sonrasi bosluk (sn).
"""

INTRO_SILENCE = 2.2   # sn - muzik girisi (sozsuz)
OUTRO_SILENCE = 3.0   # sn - muzik cikisi (sozsuz)

LINES = [
    dict(id="l01", text="Haydi minik eller, merhaba!",           action="wave_hello", gap_after=0.7, banner="Haydi Minik Eller!"),
    dict(id="l02", text="Minik ellerim burada",                  action="present_hands", gap_after=0.4),
    dict(id="l03", text="Şıp şıp şıp oynar",                     action="clap", gap_after=0.4),
    dict(id="l04", text="Bir sağa bir sola",                     action="side_to_side", gap_after=0.4),
    dict(id="l05", text="Minik ellerim oynar",                   action="present_hands", gap_after=0.8),

    dict(id="l06", text="Şıp şıp şıp, alkış yapalım",             action="clap", gap_after=0.4),
    dict(id="l07", text="Şıp şıp şıp, hep beraber",                action="clap", gap_after=0.9),

    dict(id="l08", text="Ellerim yukarı çıkıyor",                 action="hands_up", gap_after=0.4),
    dict(id="l09", text="Ellerim aşağı iniyor",                   action="hands_down", gap_after=0.4),
    dict(id="l10", text="Yukarı aşağı dans ediyor",               action="updown_dance", gap_after=0.4),
    dict(id="l11", text="Minik ellerim oynar",                    action="present_hands", gap_after=0.8),

    dict(id="l12", text="Parmaklarım kıpır kıpır",                action="wiggle_fingers", gap_after=0.4),
    dict(id="l13", text="Küçük elim sallanır",                    action="wave_hand", gap_after=0.4),
    dict(id="l14", text="Merhaba merhaba diyelim",                action="wave_hand", gap_after=0.4),
    dict(id="l15", text="Minik ellerim oynar",                    action="present_hands", gap_after=0.9),

    # Tekrar bolumu - "Super Simple Songs" tarzi basit tekrarlayan yapi icin
    # verse 1 + koro tekrar edilir (ayni sozler, ayni hareketler pekistirilir)
    dict(id="l02b", text="Minik ellerim burada",                  action="present_hands", gap_after=0.4, banner="Tekrar edelim!"),
    dict(id="l03b", text="Şıp şıp şıp oynar",                     action="clap", gap_after=0.4),
    dict(id="l04b", text="Bir sağa bir sola",                     action="side_to_side", gap_after=0.4),
    dict(id="l06b", text="Şıp şıp şıp, alkış yapalım",             action="clap", gap_after=0.4),
    dict(id="l07b", text="Şıp şıp şıp, hep beraber",                action="clap", gap_after=0.9),

    dict(id="l16", text="Şıp şıp, yukarı, aşağı, sallan",          action="fast_repeat", gap_after=0.4),
    dict(id="l17", text="Minik ellerim oynar, oynar, oynar",       action="fast_repeat", gap_after=0.9),

    dict(id="l18", text="Hoşça kal minik eller, hoşça kal!",       action="wave_bye", gap_after=0.4, banner="Hoşça kal!"),
]

TITLE = "Minik Ellerim"
SUBTITLE_KEYWORDS = {
    "l01": "Merhaba!",
    "l02": "Eller burada!",
    "l03": "Şıp şıp şıp!",
    "l04": "Sağa - sola!",
    "l05": "Oynar!",
    "l06": "Alkış!",
    "l07": "Hep beraber!",
    "l08": "Yukarı!",
    "l09": "Aşağı!",
    "l10": "Dans!",
    "l11": "Oynar!",
    "l12": "Kıpır kıpır!",
    "l13": "Sallanır!",
    "l14": "Merhaba!",
    "l15": "Oynar!",
    "l16": "Hepsi birden!",
    "l17": "Oynar oynar!",
    "l18": "Hoşça kal!",
    "l02b": "Eller burada!",
    "l03b": "Şıp şıp şıp!",
    "l04b": "Sağa - sola!",
    "l06b": "Alkış!",
    "l07b": "Hep beraber!",
}
