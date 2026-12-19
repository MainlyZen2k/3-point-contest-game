package com.moneytime.game;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.utils.Array;
import com.badlogic.gdx.utils.JsonValue;
import com.badlogic.gdx.utils.JsonReader;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;

/** Cosmetic item catalog + opponents + level thresholds, loaded from data/items.json. */
public final class Items {
    public static final String[] TYPES = {"jersey", "shoes", "headband", "glasses", "wristband", "sleeve", "ball"};

    public static class Item {
        public String id;
        public String type;
        public String name;
        public int price;
        public int lvl;
    }

    public static class Opponent {
        public String id;
        public String name;
        public float skill;
        public int lvl;
        public int reward;
        public float[] jersey;
        public float[] shoes;
        public String skin;
        public float[] band; // headband color or null
    }

    public final Map<String, Item> byId = new HashMap<String, Item>();
    public final Map<String, Array<Item>> byType = new LinkedHashMap<String, Array<Item>>();
    public final Array<Opponent> opponents = new Array<Opponent>();
    public final int[] levels;
    public final String[] themes = {"dusk", "day", "night"};
    public final int[] themeLevels = {1, 2, 4};
    public final String[] skins;

    public Items() {
        for (String t : TYPES) {
            byType.put(t, new Array<Item>());
        }
        JsonValue root = new JsonReader().parse(Gdx.files.internal("data/items.json"));
        for (JsonValue v : root.get("items")) {
            Item it = new Item();
            it.id = v.getString("id");
            it.type = v.getString("type");
            it.name = v.getString("name");
            it.price = v.getInt("price");
            it.lvl = v.getInt("lvl", 1);
            byId.put(it.id, it);
            byType.get(it.type).add(it);
        }
        for (JsonValue v : root.get("opponents")) {
            Opponent op = new Opponent();
            op.id = v.getString("id");
            op.name = v.getString("name");
            op.skill = v.getFloat("skill");
            op.lvl = v.getInt("lvl");
            op.reward = v.getInt("reward");
            op.skin = v.getString("skin", "#8d5a3a");
            JsonValue j = v.get("jersey");
            op.jersey = new float[]{j.getFloat(0), j.getFloat(1), j.getFloat(2)};
            j = v.get("shoes");
            op.shoes = new float[]{j.getFloat(0), j.getFloat(1), j.getFloat(2)};
            JsonValue b = v.get("band");
            if (b != null && !b.isNull()) {
                op.band = new float[]{b.getFloat(0), b.getFloat(1), b.getFloat(2)};
            }
            opponents.add(op);
        }
        int[] lv = root.get("levels").asIntArray();
        levels = new int[lv.length];
        for (int i = 0; i < lv.length; i++) {
            levels[i] = lv[i];
        }
        skins = root.get("skins").asStringArray();
    }

    public int levelFor(int xp) {
        int lvl = 1;
        for (int i = 0; i < levels.length; i++) {
            if (xp >= levels[i]) {
                lvl = i + 1;
            }
        }
        return lvl;
    }

    public int xpForLevel(int lvl) {
        if (lvl <= 1) {
            return 0;
        }
        if (lvl - 1 < levels.length) {
            return levels[lvl - 1];
        }
        return levels[levels.length - 1];
    }
}
