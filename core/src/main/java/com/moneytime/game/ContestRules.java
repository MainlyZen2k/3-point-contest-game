package com.moneytime.game;

import com.badlogic.gdx.math.MathUtils;
import com.badlogic.gdx.math.Vector2;

import java.util.ArrayList;
import java.util.List;

/** NBA-accurate 3-point contest geometry, sequence and scoring. */
public final class ContestRules {
    private ContestRules() {
    }

    // Court metrics (meters)
    public static final float RIM_HEIGHT = 3.05f;
    public static final float RIM_RADIUS = 0.2286f;
    public static final float RIM_TUBE = 0.020f;
    public static final float BALL_RADIUS = 0.1219f;
    public static final float BOARD_Z = -0.45f;
    public static final float BOARD_HALF_W = 0.915f;
    public static final float BOARD_BOT = 2.90f;
    public static final float BOARD_TOP = 3.95f;
    public static final float LAUNCH_HEIGHT = 2.05f;
    public static final float LAUNCH_ANGLE = 52f;

    // Contest format
    public static final int TOTAL_SHOTS = 27;
    public static final int MAX_SCORE = 40;
    public static final float ROUND_TIME = 70f;
    public static final float DEEP_BONUS_RADIUS = 9.0f;

    // Scoring / economy
    public static final int PTS_REGULAR = 1;
    public static final int PTS_MONEY = 2;
    public static final int PTS_DEEP = 3;
    public static final int COINS_REGULAR = 1;
    public static final int COINS_MONEY = 5;
    public static final int COINS_DEEP = 10;
    public static final int COINS_SWISH = 1;
    public static final int COINS_FIRE = 1;
    public static final int COINS_WIN_AI = 50;
    public static final int STREAK_FIRE = 3;

    // Rack spots around the arc (x, z) - rim at origin, +z toward half court
    public static final Vector2[] RACK_SPOTS = {
        new Vector2(6.7f, 0.6f),    // 0 right corner
        new Vector2(5.12f, 5.12f),  // 1 right wing 45deg
        new Vector2(0f, 7.24f),     // 2 top of the key
        new Vector2(-5.12f, 5.12f), // 3 left wing 45deg
        new Vector2(-6.7f, 0.6f),   // 4 left corner
    };
    public static final Vector2 DEEP_1 = new Vector2(3.46f, 8.36f);  // between rack 1 and 2
    public static final Vector2 DEEP_2 = new Vector2(-3.46f, 8.36f); // between rack 2 and 3
    public static final String[] RACK_NAMES = {
        "RACK 1 - RIGHT CORNER", "RACK 2 - RIGHT WING", "RACK 3 - TOP OF THE KEY",
        "RACK 4 - LEFT WING", "RACK 5 - LEFT CORNER",
    };

    public static final int KIND_REGULAR = 0;
    public static final int KIND_MONEY = 1;
    public static final int KIND_DEEP = 2;

    /** One shot of the 27-shot sequence. */
    public static class Shot {
        public final Vector2 spot;
        public final int kind;
        public final int rack; // rack index, or -1 for deep balls
        public int slot;       // ball position within its rack (0..4), filled by buildSequence

        public Shot(Vector2 spot, int kind, int rack) {
            this.spot = spot;
            this.kind = kind;
            this.rack = rack;
        }

        public int points() {
            if (kind == KIND_DEEP) {
                return PTS_DEEP;
            }
            return kind == KIND_MONEY ? PTS_MONEY : PTS_REGULAR;
        }

        public int coins() {
            if (kind == KIND_DEEP) {
                return COINS_DEEP;
            }
            return kind == KIND_MONEY ? COINS_MONEY : COINS_REGULAR;
        }

        public boolean isDeep() {
            return kind == KIND_DEEP;
        }
    }

    /** Builds the ordered 27-shot sequence; moneyRack 0..4 becomes the all-money rack. */
    public static List<Shot> buildSequence(int moneyRack) {
        List<Shot> seq = new ArrayList<Shot>();
        int[] order = {0, 1, 2, 3, 4};
        // order: R1, R2, deep1, R3, deep2, R4, R5
        addRack(seq, order[0], moneyRack);
        addRack(seq, order[1], moneyRack);
        seq.add(new Shot(new Vector2(DEEP_1), KIND_DEEP, -1));
        addRack(seq, order[2], moneyRack);
        seq.add(new Shot(new Vector2(DEEP_2), KIND_DEEP, -1));
        addRack(seq, order[3], moneyRack);
        addRack(seq, order[4], moneyRack);
        return seq;
    }

    private static void addRack(List<Shot> seq, int rack, int moneyRack) {
        boolean allMoney = rack == moneyRack;
        for (int i = 0; i < 5; i++) {
            int kind = allMoney ? KIND_MONEY : (i == 4 ? KIND_MONEY : KIND_REGULAR);
            seq.add(new Shot(new Vector2(RACK_SPOTS[rack]), kind, rack));
        }
    }

    /** Ideal launch speed for a spot (used for power meter sweet spot). */
    public static float idealSpeedFor(Vector2 spot, float launchH) {
        float d = MathUtil.dist2D(spot.x, spot.y, 0f, 0f);
        return MathUtil.idealSpeed(d, RIM_HEIGHT - launchH, LAUNCH_ANGLE);
    }

    /** Reference speed: top of the key. */
    public static final float V50 = idealSpeedFor(RACK_SPOTS[2], LAUNCH_HEIGHT);

    /** Power meter value (0..1) that is ideal for this spot. */
    public static float idealPower(Vector2 spot) {
        float v = idealSpeedFor(spot, LAUNCH_HEIGHT);
        return MathUtils.clamp((v / V50 - 0.8f) / 0.4f, 0.05f, 0.95f);
    }

    /** Launch speed for power p. */
    public static float speedForPower(float p) {
        return V50 * (0.8f + 0.4f * p);
    }
}
