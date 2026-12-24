"""Masking check: play the shipped files together the way the game would, and ask of every important sound: in how many third-octave bands does it rise above everything else,
on headphones and through a phone-sized speaker (modelled as a steep high-pass at 300 Hz)?"""
import qa
from common import *
from build import decode
M = json.load(open(OUT + "/manifest.json"))["files"]
MUS, AMB = -3., 0.
def g(k): m = M[k]; x = decode(f"{OUT}/{m['file']}", m["ch"]); return x if x.ndim == 2 else np.repeat(x[:, None], 2, 1) * .7071
def bed(items, d, t0=8.):
    y = np.zeros((int(d * SR), 2))
    for k, gain in items:
        x = g(k); m = M[k]; a = int(m["loopStart"] * SR); L = int(round(m["loopLen"] * SR)); p = x[a: a + L]; r = int(t0 * SR) % L if k.startswith("music") else 0; p = np.roll(p, -r, 0); y += np.tile(p, (len(y) // L + 1, 1))[: len(y)] * db(gain)
    return y
def bands(x): return qa.third(x)
SEL = (qa.CF >= 125) & (qa.CF <= 8000)
SC = {
 "cruise": ([("music_flight_base", MUS), ("music_flight_rhythm", MUS), ("music_flight_melody", MUS), ("flight_wind_low_loop", 0)], ["dragon_wing_light_1", "dragon_wing_heavy_2", "dragon_chirrup_2", "dragon_growl_1", "dragon_roar_young_1", "whale_song_1", "sting_discovery"], 30),
 "dive, everything on": ([("music_flight_base", MUS), ("music_flight_rhythm", MUS), ("music_flight_melody", MUS), ("music_flight_high", MUS), ("flight_wind_high_loop", 0)], ["dragon_wing_open", "dragon_wing_heavy_1", "flight_pass_1", "dragon_roar_grown_1", "dragon_roar_magnificent_1", "flight_skim_loop"], 30),
 "fight on foot in rain": ([("music_combat_base", MUS), ("music_combat_intense", MUS), ("weather_rain_loop", 0)], ["sword_swing_1", "hit_husk_1", "hit_metal_1", "hit_block", "hit_parry", "player_hurt_f_1", "unsaid_attack_1", "unsaid_name_1", "magic_ember_impact", "magic_toll_cast", "dragon_fire_loop", "weather_thunder_near_1", "foot_stone_1"], 20),
 "Tolven by day": ([("music_village", MUS - 5), ("people_market_loop", 0)], ["voice_oldwoman_greet", "voice_man_ask", "voice_girl_laugh", "voice_smith_grief", "town_anvil_1", "town_handbell_1", "foot_wood_1", "life_sheep_1", "bell_grandmother"], 20),
 "night by the lake": ([("music_night_base", MUS), ("music_night_lead", MUS), ("amb_night_loop", 0), ("amb_lake_loop", 0)], ["life_wolf_howl_1", "amb_owl_1", "voice_hushed_ask", "unsaid_whisper_loop", "dragon_breath_calm_loop", "dragon_rumble_loop", "walker_step_1", "foot_grass_1", "whale_song_3"], 25),
}
if __name__ == "__main__":
    bad = []
    for n, (b, fg, d) in SC.items():
        B = bed(b, d); tb = bands(B); pb = bands(sg.sosfilt(sos("high", 300, 4), B, axis=0)); print(f"\n{n}: bed {lufs(B):.1f} LUFS, peak {tpeak(B):.1f} dBTP")
        for k in fg:
            if k not in M: print("  missing", k); continue
            x = g(k); m = np.convolve((mono(x) ** 2), np.ones(int(.3 * SR)) / (.3 * SR), "same"); i = int(np.argmax(m)); s = x[max(0, i - int(.15 * SR)): i + int(.15 * SR)]; s = s if len(s) > 16384 else np.pad(s, ((0, 16384 - len(s)), (0, 0))) * math.sqrt(16384 / len(s)); e = (bands(s) - tb)[SEL]; p = (bands(sg.sosfilt(sos("high", 300, 4), s, axis=0)) - pb)[SEL & (qa.CF >= 250)]
            c = "" if (p > 3).sum() >= 3 or p.max() > 6 else "  <-- may be lost"; print(f"  {k:28s} above the bed by up to {e.max():5.1f} dB, in {int((e > 3).sum()):2d}/{SEL.sum()} bands; phone {p.max():5.1f} dB, {int((p > 3).sum()):2d} bands{c}"); bad += [(n, k)] if c else []
    print("\nmay be masked:", bad)
