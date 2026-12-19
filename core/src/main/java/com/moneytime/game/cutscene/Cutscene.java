package com.moneytime.game.cutscene;

import com.badlogic.gdx.graphics.Camera;
import com.badlogic.gdx.math.MathUtils;
import com.badlogic.gdx.math.Vector3;
import com.moneytime.game.game.Hud;

import java.util.ArrayList;
import java.util.List;

/** Scripted camera + text cutscenes (intro fly-around, win / lose outros). */
public final class Cutscene {
    private static class Step {
        float dur;
        Vector3 camFrom = new Vector3(), camTo = new Vector3();
        Vector3 lookFrom = new Vector3(), lookTo = new Vector3();
        String big, sub;

        Step(float dur, Vector3 cf, Vector3 ct, Vector3 lf, Vector3 lt, String big, String sub) {
            this.dur = dur;
            camFrom.set(cf);
            camTo.set(ct);
            lookFrom.set(lf);
            lookTo.set(lt);
            this.big = big;
            this.sub = sub;
        }
    }

    private final List<Step> steps = new ArrayList<Step>();
    private int idx = 0;
    private float t = 0f;
    public boolean done = false;
    private final Hud hud;

    public Cutscene(Hud hud) {
        this.hud = hud;
    }

    public void addStep(float dur, Vector3 cf, Vector3 ct, Vector3 lf, Vector3 lt, String big, String sub) {
        steps.add(new Step(dur, cf, ct, lf, lt, big, sub));
    }

    public void begin() {
        idx = 0;
        t = 0;
        done = steps.isEmpty();
    }

    public void skip() {
        finish();
    }

    private void finish() {
        done = true;
        hud.hideCutsceneText();
    }

    public void update(float dt, Camera cam) {
        if (done || idx >= steps.size()) {
            finish();
            return;
        }
        Step s = steps.get(idx);
        t += dt;
        float k = MathUtils.clamp(t / s.dur, 0, 1);
        apply(k, cam);
        if (t >= s.dur) {
            t = 0;
            idx++;
            if (idx >= steps.size()) {
                finish();
            }
        }
    }

    private void apply(float k, Camera cam) {
        Step s = steps.get(idx);
        float e = com.moneytime.game.MathUtil.smooth(k);
        cam.position.set(s.camFrom).lerp(s.camTo, e);
        Vector3 look = new Vector3(s.lookFrom).lerp(s.lookTo, e);
        cam.lookAt(look);
        cam.update();
        if (s.big != null) {
            hud.showCutsceneText(s.big, s.sub);
        } else {
            hud.hideCutsceneText();
        }
    }

    /** Intro fly-around for the contest start. */
    public static Cutscene intro(Hud hud, float spotX, float spotZ) {
        Cutscene c = new Cutscene(hud);
        c.addStep(3.0f,
            new Vector3(16, 11, 20), new Vector3(-16, 8, 20),
            new Vector3(0, 2, 5), new Vector3(0, 2.4f, 5),
            "MONEY TIME", "70 SECONDS  -  27 SHOTS  -  40 POINTS");
        c.addStep(2.4f,
            new Vector3(-2.6f, 3.0f, 3.6f), new Vector3(2.6f, 3.0f, 3.6f),
            new Vector3(0, 3.05f, 0), new Vector3(0, 3.05f, 0),
            "5 RACKS + 2 DEEP THREES", "SHOOT IN SEQUENCE");
        c.addStep(2.0f,
            new Vector3(spotX + 5.5f, 1.5f, spotZ + 6.5f), new Vector3(spotX + 0.2f, 1.9f, spotZ + 4.9f),
            new Vector3(0, 2.4f, 0), new Vector3(0, 2.6f, 0),
            "MAKE IT RAIN", null);
        c.addStep(1.2f,
            new Vector3(spotX + 0.2f, 1.9f, spotZ + 4.9f), new Vector3(spotX, 2.0f, spotZ + 4.6f),
            new Vector3(0, 2.6f, 0), new Vector3(0, 2.7f, 0),
            "READY...", null);
        c.addStep(0.6f,
            new Vector3(spotX, 2.0f, spotZ + 4.6f), new Vector3(spotX, 2.0f, spotZ + 4.6f),
            new Vector3(0, 2.7f, 0), new Vector3(0, 2.7f, 0),
            "GO!", null);
        return c;
    }

    /** Win outro: confetti orbit around the player. */
    public static Cutscene outroWin(Hud hud, float spotX, float spotZ) {
        Cutscene c = new Cutscene(hud);
        float cx = spotX, cz = spotZ;
        c.addStep(4.2f,
            new Vector3(cx + 4.5f, 2.2f, cz + 4.5f), new Vector3(cx - 4.5f, 2.6f, cz + 4.5f),
            new Vector3(cx, 1.4f, cz), new Vector3(cx, 1.6f, cz),
            "MONEY!", "THE CROWD GOES WILD");
        c.addStep(2.6f,
            new Vector3(cx - 3.5f, 1.6f, cz + 5f), new Vector3(cx + 1.5f, 1.2f, cz + 6.5f),
            new Vector3(cx, 1.5f, cz), new Vector3(cx, 1.5f, cz),
            null, null);
        return c;
    }

    /** Lose outro. */
    public static Cutscene outroLose(Hud hud, float spotX, float spotZ) {
        Cutscene c = new Cutscene(hud);
        c.addStep(3.0f,
            new Vector3(spotX + 4f, 1.8f, spotZ + 4f), new Vector3(spotX - 3f, 1.5f, spotZ + 5.5f),
            new Vector3(spotX, 1.3f, spotZ), new Vector3(spotX, 1.3f, spotZ),
            "GOOD GAME", "NEXT TIME, BETTER LUCK");
        return c;
    }

    /** Celebration orbit used for solo high scores. */
    public static Cutscene outroSolo(Hud hud, float spotX, float spotZ) {
        Cutscene c = new Cutscene(hud);
        c.addStep(3.6f,
            new Vector3(spotX + 4.5f, 2.3f, spotZ + 4.5f), new Vector3(spotX - 4.5f, 2.5f, spotZ + 4.5f),
            new Vector3(spotX, 1.5f, spotZ), new Vector3(spotX, 1.5f, spotZ),
            "ON FIRE!", "THAT'S A BAG - COLLECT YOUR COINS");
        return c;
    }
}
