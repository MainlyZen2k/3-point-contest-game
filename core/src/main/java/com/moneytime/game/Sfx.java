package com.moneytime.game;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.audio.Music;
import com.badlogic.gdx.audio.Sound;

/** Sound + music helper honoring the profile's sound toggle. */
public final class Sfx {
    public static boolean enabled = true;

    private Sfx() {
    }

    public static void play(String name, float vol) {
        if (!enabled || vol <= 0f) {
            return;
        }
        Sound s = MoneyTimeGame.assets.sound(name);
        if (s != null) {
            s.play(vol);
        }
    }

    public static void click() {
        play("click", 0.6f);
    }

    public static void coin() {
        play("coin", 0.8f);
    }

    public static void setMusicPlaying(boolean playing) {
        Music m = MoneyTimeGame.assets.music();
        if (enabled && playing) {
            if (!m.isPlaying()) {
                m.play();
            }
        } else if (m.isPlaying()) {
            m.pause();
        }
    }
}
