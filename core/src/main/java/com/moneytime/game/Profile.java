package com.moneytime.game;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.Preferences;
import com.badlogic.gdx.utils.Array;
import com.badlogic.gdx.utils.Json;
import com.badlogic.gdx.utils.ObjectMap;

/** Player profile: coins, XP, owned + equipped cosmetics, settings, career progress. */
public final class Profile {
    public static class State {
        public int coins = 150;
        public int xp = 0;
        public int best = 0;
        public int career = 0; // number of ladder opponents beaten
        public int skinIdx = 0;
        public int rounds = 0;
        public int makes = 0;
        public int bestStreak = 0;
        public boolean sound = true;
        public boolean quality = true; // shadows on
        public String theme = "dusk";
        public Array<String> owned = new Array<String>();
        public ObjectMap<String, String> equipped = new ObjectMap<String, String>();
        public ObjectMap<String, Integer> beats = new ObjectMap<String, Integer>(); // opponent id -> win count
    }

    public State state = new State();
    public final Items items;
    private final Preferences prefs;
    private final Json json = new Json();

    public Profile(Items items) {
        this.items = items;
        prefs = Gdx.app.getPreferences("money_time_save");
        String s = prefs.getString("state", null);
        if (s != null) {
            try {
                state = json.fromJson(State.class, s);
            } catch (Exception e) {
                state = new State();
            }
        }
        // defaults owned + equipped
        ensure("jersey_jt_white");
        ensure("shoes_st_white");
        ensure("hb_none");
        ensure("gl_none");
        ensure("wb_none");
        ensure("sl_none");
        ensure("bt_classic");
        if (!state.equipped.containsKey("jersey")) {
            state.equipped.put("jersey", "jt_white");
        }
        if (!state.equipped.containsKey("shoes")) {
            state.equipped.put("shoes", "st_white");
        }
        if (!state.equipped.containsKey("headband")) {
            state.equipped.put("headband", "hb_none");
        }
        if (!state.equipped.containsKey("glasses")) {
            state.equipped.put("glasses", "gl_none");
        }
        if (!state.equipped.containsKey("wristband")) {
            state.equipped.put("wristband", "wb_none");
        }
        if (!state.equipped.containsKey("sleeve")) {
            state.equipped.put("sleeve", "sl_none");
        }
        if (!state.equipped.containsKey("ball")) {
            state.equipped.put("ball", "bt_classic");
        }
        save();
    }

    private void ensure(String id) {
        if (!state.owned.contains(id, false)) {
            state.owned.add(id);
        }
    }

    public void save() {
        prefs.putString("state", json.toJson(state));
        prefs.flush();
    }

    // ----- accessors -----
    public int level() {
        return items.levelFor(state.xp);
    }

    public int coins() {
        return state.coins;
    }

    public int xp() {
        return state.xp;
    }

    public boolean owns(String id) {
        return state.owned.contains(id, false);
    }

    public String equipped(String type) {
        return state.equipped.get(type, "");
    }

    public void equip(String type, String id) {
        state.equipped.put(type, id);
        save();
    }

    public boolean buy(Items.Item it) {
        if (owns(it.id) || state.coins < it.price || level() < it.lvl) {
            return false;
        }
        state.coins -= it.price;
        state.owned.add(it.id);
        equip(it.type, it.id);
        save();
        return true;
    }

    /** Adds coins + xp, returns true if leveled up. */
    public boolean award(int coins, int xp) {
        state.coins += coins;
        int before = level();
        state.xp += xp;
        save();
        return level() > before;
    }

    public void recordRound(int score, int makes, int streak) {
        state.rounds++;
        state.makes += makes;
        if (score > state.best) {
            state.best = score;
        }
        if (streak > state.bestStreak) {
            state.bestStreak = streak;
        }
        save();
    }

    public boolean beatOpponent(Items.Opponent op, int myScore, int aiScore) {
        if (myScore <= aiScore) {
            return false;
        }
        int idx = opponentsIndexOf(op.id);
        if (idx > state.career) {
            state.career = idx + 1;
        }
        state.beats.put(op.id, state.beats.get(op.id, 0) + 1);
        save();
        return true;
    }

    public int opponentsIndexOf(String id) {
        for (int i = 0; i < items.opponents.size; i++) {
            if (items.opponents.get(i).id.equals(id)) {
                return i;
            }
        }
        return -1;
    }

    public int beatCount(String id) {
        return state.beats.get(id, 0);
    }
}
