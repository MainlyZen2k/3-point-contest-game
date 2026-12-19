package com.moneytime.game;

import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.g2d.BitmapFont;
import com.badlogic.gdx.graphics.g2d.TextureRegion;
import com.badlogic.gdx.scenes.scene2d.Actor;
import com.badlogic.gdx.scenes.scene2d.ui.Image;
import com.badlogic.gdx.scenes.scene2d.ui.Label;
import com.badlogic.gdx.scenes.scene2d.ui.TextButton;
import com.badlogic.gdx.scenes.scene2d.utils.Drawable;
import com.badlogic.gdx.scenes.scene2d.utils.TextureRegionDrawable;

/** UI palette + widget factory (skin-less scene2d). */
public final class UiTheme {
    public static final Color BG = new Color(0.05f, 0.06f, 0.08f, 0.85f);
    public static final Color ACCENT = new Color(0.93f, 0.52f, 0.18f, 1);
    public static final Color ACCENT_DARK = new Color(0.72f, 0.38f, 0.12f, 1);
    public static final Color GOLD = new Color(0.94f, 0.76f, 0.28f, 1);
    public static final Color GREEN = new Color(0.28f, 0.72f, 0.44f, 1);
    public static final Color RED = new Color(0.86f, 0.3f, 0.25f, 1);
    public static final Color TEXT = new Color(0.96f, 0.97f, 0.98f, 1);
    public static final Color SUBTLE = new Color(0.66f, 0.71f, 0.78f, 1);

    private UiTheme() {
    }

    public static Label label(String text, int size, Color col) {
        BitmapFont f = size >= 50 ? MoneyTimeGame.assets.font("big") : (size >= 30 ? MoneyTimeGame.assets.font("med") : MoneyTimeGame.assets.font("small"));
        Label.LabelStyle st = new Label.LabelStyle(f, col);
        Label l = new Label(text, st);
        l.setFontScale(size >= 50 ? size / 58f : (size >= 30 ? size / 34f : size / 22f));
        return l;
    }

    public static TextButton button(String text, String drawableKey) {
        TextButton.TextButtonStyle st = new TextButton.TextButtonStyle();
        st.font = MoneyTimeGame.assets.font("med");
        st.fontColor = TEXT;
        st.up = MoneyTimeGame.assets.region(drawableKey);
        st.down = MoneyTimeGame.assets.region(drawableKey.equals("btn") ? "btnDown" : drawableKey);
        TextButton b = new TextButton(text, st);
        b.pad(10, 24, 12, 24);
        return b;
    }

    public static TextButton button(String text) {
        return button(text, "btn");
    }

    public static Image icon(String name, float size) {
        Image img = new Image(new TextureRegionDrawable(new TextureRegion(MoneyTimeGame.assets.tex("ui/" + name))));
        img.setSize(size, size);
        return img;
    }

    public static Image image(String key, float w, float h) {
        Image img = new Image(new TextureRegionDrawable(new TextureRegion(MoneyTimeGame.assets.tex(key))));
        img.setSize(w, h);
        return img;
    }

    public static Image fill(float w, float h, Color c) {
        Image img = new Image(MoneyTimeGame.assets.region("white"));
        img.setSize(w, h);
        img.setColor(c);
        return img;
    }

    public static Drawable panel() {
        return MoneyTimeGame.assets.region("panel");
    }

    public static void onClick(Actor a, final Runnable r) {
        a.addListener(new com.badlogic.gdx.scenes.scene2d.InputListener() {
            @Override
            public boolean touchDown(com.badlogic.gdx.scenes.scene2d.InputEvent e, float x, float y, int p, int b) {
                return true;
            }

            @Override
            public void touchUp(com.badlogic.gdx.scenes.scene2d.InputEvent e, float x, float y, int p, int b) {
                if (x >= 0 && x <= a.getWidth() && y >= -8 && y <= a.getHeight() + 8) {
                    Sfx.click();
                    r.run();
                }
            }
        });
    }
}
