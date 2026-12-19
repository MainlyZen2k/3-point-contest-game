package com.moneytime.game;

import com.badlogic.gdx.Game;
import com.moneytime.game.screens.GameScreen;
import com.moneytime.game.screens.MenuScreen;
import com.moneytime.game.screens.ShopScreen;

/** Entry point: owns global services and screen switching. */
public final class MoneyTimeGame extends Game {
    public static Assets assets;
    public static Profile profile;
    public static Items items;
    public static MoneyTimeGame i;

    @Override
    public void create() {
        i = this;
        items = new Items();
        assets = new Assets();
        profile = new Profile(items);
        Sfx.enabled = profile.state.sound;
        setScreen(new MenuScreen());
    }

    public void showMenu() {
        setScreen(new MenuScreen());
    }

    public void showShop() {
        setScreen(new ShopScreen());
    }

    /** mode: 0 solo, 1 vs ai. opponentId null in solo. */
    public void showGame(int mode, String opponentId) {
        setScreen(new GameScreen(mode, opponentId));
    }

    @Override
    public void dispose() {
        super.dispose();
        if (assets != null) {
            assets.dispose();
        }
    }
}
