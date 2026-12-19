package com.moneytime.game.ball;

import com.badlogic.gdx.graphics.g3d.Model;
import com.badlogic.gdx.graphics.g3d.ModelInstance;
import com.badlogic.gdx.graphics.g3d.attributes.ColorAttribute;
import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.math.MathUtils;
import com.badlogic.gdx.math.Quaternion;
import com.badlogic.gdx.math.Vector3;
import com.moneytime.game.ContestRules;
import com.moneytime.game.MathUtil;

/** Basketball entity: launch, sub-stepped ballistic physics with rim,
 *  backboard and floor collisions, and score detection. */
public final class Ball {
    public final ModelInstance instance;
    private final Model model; // owned model so fire tint is safe to mutate

    public final Vector3 pos = new Vector3();
    public final Vector3 vel = new Vector3();
    private final Vector3 prev = new Vector3();
    private final Vector3 spinAxis = new Vector3(1, 0, 0);
    private float spin = 0f;
    private final Quaternion quat = new Quaternion();
    private final Vector3 tmp = new Vector3();
    private final Vector3 tmp2 = new Vector3();

    public boolean active = false;
    public boolean rendered = false;
    public boolean scored = false;
    public boolean swish = false;
    public boolean touchedRim = false;
    public boolean touchedBoard = false;
    public boolean resting = false;
    public float airTime = 0f;
    public float rimSoundImpact = 0f;
    public float boardSoundImpact = 0f;
    public float floorSoundImpact = 0f;

    public Ball(Model sourceModel, Color tint) {
        model = sourceModel;
        instance = new ModelInstance(model);
        if (tint != null) {
            for (com.badlogic.gdx.graphics.g3d.Material m : instance.materials) {
                m.set(ColorAttribute.createDiffuse(tint));
            }
        }
        rendered = false;
    }

    public void setVisible(boolean v) {
        rendered = v;
    }

    public boolean isVisible() {
        return rendered;
    }

    public void launch(Vector3 p, Vector3 v) {
        pos.set(p);
        vel.set(v);
        prev.set(p);
        active = true;
        scored = false;
        swish = false;
        touchedRim = false;
        touchedBoard = false;
        resting = false;
        airTime = 0f;
        rimSoundImpact = 0f;
        boardSoundImpact = 0f;
        floorSoundImpact = 0f;
        spinAxis.set(v.x, 0, v.z).nor();
        spin = 0f;
        rendered = true;
        syncTransform();
    }

    public void reset() {
        active = false;
        rendered = false;
    }

    /** One frame of physics (called at fixed 60hz steps by the runner). */
    public void step(float dt) {
        if (!active || resting) {
            return;
        }
        int sub = 4;
        float h = dt / sub;
        for (int i = 0; i < sub; i++) {
            prev.set(pos);
            vel.y -= 9.81f * h;
            pos.add(tmp.set(vel).scl(h));
            airTime += h;
            collideRim(h);
            collideBoard();
            collideFloor();
            checkScore();
            if (scored && pos.y < ContestRules.RIM_HEIGHT && pos.y > ContestRules.RIM_HEIGHT - 0.45f) {
                // net drag
                vel.scl(1f - MathUtils.clamp(6f * h, 0f, 0.5f));
                vel.x *= 1f - 4f * h;
                vel.z *= 1f - 4f * h;
            }
            if (resting) {
                break;
            }
        }
        spin -= vel.len() * dt * 2.2f;
        syncTransform();
    }

    private void syncTransform() {
        instance.transform.setToTranslation(pos);
        quat.setFromAxisRad(spinAxis, spin);
        instance.transform.rotate(quat);
    }

    private void collideRim(float h) {
        float dxz = MathUtil.dist2D(pos.x, pos.z, 0, 0);
        if (dxz < 0.001f || Math.abs(pos.y - ContestRules.RIM_HEIGHT) > ContestRules.BALL_RADIUS + 0.12f) {
            return;
        }
        // nearest point on rim ring
        tmp.set(pos.x, 0, pos.z).nor().scl(ContestRules.RIM_RADIUS);
        tmp.y = ContestRules.RIM_HEIGHT;
        tmp2.set(pos).sub(tmp);
        float d = tmp2.len();
        float minD = ContestRules.BALL_RADIUS + ContestRules.RIM_TUBE;
        if (d < minD && d > 0.0001f) {
            tmp2.scl(1f / d);
            pos.set(tmp).add(tmp2.scl(minD));
            float vn = vel.dot(tmp2);
            if (vn < 0) {
                vel.add(tmp2.scl(-1.55f * vn));
                vel.scl(0.88f);
                rimSoundImpact = Math.max(rimSoundImpact, Math.abs(vn));
            }
            touchedRim = true;
        }
    }

    private void collideBoard() {
        if (pos.z - ContestRules.BALL_RADIUS < ContestRules.BOARD_Z
            && pos.z > ContestRules.BOARD_Z - 0.3f
            && Math.abs(pos.x) < ContestRules.BOARD_HALF_W + 0.05f
            && pos.y > ContestRules.BOARD_BOT - 0.05f && pos.y < ContestRules.BOARD_TOP + 0.05f
            && vel.z < 0) {
            pos.z = ContestRules.BOARD_Z + ContestRules.BALL_RADIUS;
            boardSoundImpact = Math.max(boardSoundImpact, -vel.z);
            vel.z = -vel.z * 0.62f;
            vel.x *= 0.92f;
            vel.y *= 0.92f;
            touchedBoard = true;
        }
    }

    private void collideFloor() {
        if (pos.y - ContestRules.BALL_RADIUS < 0 && vel.y < 0) {
            pos.y = ContestRules.BALL_RADIUS;
            floorSoundImpact = Math.max(floorSoundImpact, -vel.y);
            vel.y = -vel.y * 0.52f;
            vel.x *= 0.8f;
            vel.z *= 0.8f;
            if (vel.len2() < 0.55f) {
                resting = true;
                vel.setZero();
                pos.y = ContestRules.BALL_RADIUS;
            }
        }
    }

    private void checkScore() {
        if (scored) {
            return;
        }
        if (prev.y > ContestRules.RIM_HEIGHT && pos.y <= ContestRules.RIM_HEIGHT) {
            float dxz = MathUtil.dist2D(pos.x, pos.z, 0, 0);
            if (dxz < ContestRules.RIM_RADIUS - ContestRules.BALL_RADIUS * 0.42f) {
                scored = true;
                swish = !touchedRim && !touchedBoard;
            }
        }
    }

    /** True when the shot is done (scored or clearly missed). */
    public boolean resolved() {
        if (scored) {
            return true;
        }
        return (pos.y < 0.85f && vel.y < 0 && airTime > 0.45f) || airTime > 3.2f || resting;
    }
}
