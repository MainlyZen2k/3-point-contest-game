package com.moneytime.game.fx;

import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.graphics.VertexAttributes;
import com.badlogic.gdx.graphics.g3d.Material;
import com.badlogic.gdx.graphics.g3d.Model;
import com.badlogic.gdx.graphics.g3d.ModelInstance;
import com.badlogic.gdx.graphics.g3d.attributes.BlendingAttribute;
import com.badlogic.gdx.graphics.g3d.attributes.ColorAttribute;
import com.badlogic.gdx.graphics.g3d.utils.ModelBuilder;
import com.badlogic.gdx.math.MathUtils;
import com.badlogic.gdx.math.Vector3;
import com.badlogic.gdx.utils.Array;
import com.moneytime.game.Assets;

/** Celebration confetti: colored falling quads. */
public final class Confetti {
    private static final Color[] COLORS = {
        new Color(0.94f, 0.76f, 0.28f, 1), new Color(0.9f, 0.3f, 0.25f, 1),
        new Color(0.3f, 0.7f, 0.9f, 1), new Color(0.95f, 0.95f, 0.96f, 1),
        new Color(0.6f, 0.4f, 0.9f, 1), new Color(0.35f, 0.8f, 0.5f, 1),
    };

    private static class Piece {
        ModelInstance inst;
        boolean visible = false;
        Vector3 pos = new Vector3();
        Vector3 vel = new Vector3();
        float rot, rotSpeed, swayPhase;
        float size;
    }

    private final Array<Piece> pieces = new Array<Piece>();
    private final Array<Model> models = new Array<Model>();
    private boolean active = false;
    private float t = 0f;

    public Confetti(Assets assets) {
        for (Color c : COLORS) {
            ModelBuilder mb = new ModelBuilder();
            Material mat = new Material(ColorAttribute.createDiffuse(c));
            mat.set(new BlendingAttribute(true, GL20.GL_SRC_ALPHA, GL20.GL_ONE_MINUS_SRC_ALPHA, 0.95f));
            mb.begin();
            mb.node().id = "p";
            mb.part("p", GL20.GL_TRIANGLES, VertexAttributes.Usage.Position | VertexAttributes.Usage.Normal, mat)
                .rect(0, 0, 0, 0.08f, 0, 0, 0.08f, 0, 0.11f, 0, 0, 0.11f, 0, 1, 0);
            Model m = mb.end();
            models.add(m);
        }
        for (int i = 0; i < 130; i++) {
            Piece p = new Piece();
            p.inst = new ModelInstance(models.get(i % models.size));
            respawn(p, true);
            pieces.add(p);
        }
    }

    private void respawn(Piece p, boolean initial) {
        p.pos.set(MathUtils.random(-8f, 8f), initial ? MathUtils.random(2f, 12f) : 9f + MathUtils.random(2f),
            MathUtils.random(-2f, 12f));
        p.vel.set(MathUtils.random(-0.4f, 0.4f), MathUtils.random(-1.6f, -1.0f), MathUtils.random(-0.3f, 0.3f));
        p.rot = MathUtils.random(0, 360);
        p.rotSpeed = MathUtils.random(120, 420);
        p.swayPhase = MathUtils.random(0, 6.28f);
        p.size = MathUtils.random(0.7f, 1.4f);
        p.inst.transform.setToTranslation(p.pos).scale(p.size, p.size, p.size).rotate(Vector3.Y, p.rot);
    }

    public void start() {
        active = true;
        t = 0;
        for (Piece p : pieces) {
            p.visible = true;
        }
    }

    public void stop() {
        active = false;
        for (Piece p : pieces) {
            p.visible = false;
        }
    }

    public boolean isActive() {
        return active;
    }

    public void update(float dt) {
        if (!active) {
            return;
        }
        t += dt;
        if (t > 9f) {
            stop();
            return;
        }
        for (Piece p : pieces) {
            p.pos.add(p.vel.x * dt + (float) Math.sin(t * 3 + p.swayPhase) * 0.25f * dt,
                p.vel.y * dt, p.vel.z * dt);
            p.rot += p.rotSpeed * dt;
            if (p.pos.y < 0.05f) {
                if (t > 7f) {
                    p.visible = false;
                    continue;
                }
                respawn(p, false);
            }
            p.inst.transform.setToTranslation(p.pos).scale(p.size, p.size, p.size)
                .rotate(Vector3.Y, p.rot).rotate(Vector3.X, p.rot * 0.7f);
        }
    }

    public void render(com.badlogic.gdx.graphics.g3d.ModelBatch batch, com.badlogic.gdx.graphics.Camera cam) {
        if (!active) {
            return;
        }
        batch.begin(cam);
        for (Piece p : pieces) {
            if (p.visible) {
                batch.render(p.inst);
            }
        }
        batch.end();
    }

    public void dispose() {
        for (Model m : models) {
            m.dispose();
        }
    }
}
