package com.moneytime.game;

import com.badlogic.gdx.math.MathUtils;

/** Small math helpers + ballistic launch solver. */
public final class MathUtil {
    private MathUtil() {
    }

    public static float smooth(float t) {
        t = MathUtils.clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    public static float lerp(float a, float b, float t) {
        return a + (b - a) * t;
    }

    public static float approach(float cur, float target, float rate, float dt) {
        return cur + (target - cur) * MathUtils.clamp(rate * dt, 0f, 1f);
    }

    /** Ideal launch speed (m/s) for horizontal distance d, height gain h, launch angle deg. */
    public static float idealSpeed(float d, float h, float angleDeg) {
        double th = Math.toRadians(angleDeg);
        double cos = Math.cos(th);
        double tan = Math.tan(th);
        double denom = 2.0 * cos * cos * (d * tan - h);
        if (denom <= 0.001) {
            return -1f;
        }
        return (float) Math.sqrt(9.81 * d * d / denom);
    }

    /** Distance between two spots on the floor. */
    public static float dist2D(float x0, float z0, float x1, float z1) {
        float dx = x1 - x0;
        float dz = z1 - z0;
        return (float) Math.sqrt(dx * dx + dz * dz);
    }
}
